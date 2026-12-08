"""Integration entry points. Reuse pinned modules; never edit example inputs."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/main_pauline_v13"

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def fresh_output(path):
    target = Path(path).expanduser().resolve()
    for protected in (ROOT / "examples", ROOT / "modules", ROOT / "workflow", ROOT / "docs"):
        if target == protected or protected in target.parents:
            raise ValueError("Use a new output folder outside examples, modules, workflow and docs")
    target.mkdir(parents=True, exist_ok=False)
    return target

def module_path(name):
    lock = read(ROOT / "workflow/modules.lock.json")
    item = next(x for x in lock["modules"] if x["name"] == name)
    path = ROOT / item["path"]
    if not (path / ".git").exists():
        raise ValueError(f"Initialize {name}: python tools/hdmap_workflow.py bootstrap --module {name}")
    head = subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    if head != item["commit"]:
        raise ValueError(f"{name} checkout differs from modules.lock.json; use git submodule update --init")
    # A matching HEAD does not make modified source files reproducible.
    if subprocess.check_output(["git", "-C", str(path), "status", "--porcelain", "--untracked-files=no"], text=True).strip():
        raise ValueError(f"{name} has tracked edits; retain them and use a clean checkout")
    return path

def command(args, logfile=None, accepted=(0,)):
    if logfile:
        with Path(logfile).open("w", encoding="utf-8") as log:
            result = subprocess.run([str(a) for a in args], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    else:
        result = subprocess.run([str(a) for a in args], cwd=ROOT)
    if result.returncode not in accepted:
        raise RuntimeError(f"Command exited {result.returncode}; see {logfile or 'terminal output'}")
    return result.returncode

def verify_example():
    manifest = read(EXAMPLE / "files.sha256.json")
    for relative, digest in manifest.items():
        path = (EXAMPLE / relative).resolve()
        if EXAMPLE.resolve() not in path.parents or not path.is_file() or sha(path) != digest:
            raise ValueError(f"Example identity check failed: {relative}")
    for name in ("source_lanelet2.osm", "converter_input.osm"):
        tree = ET.parse(EXAMPLE / "input" / name).getroot()
        if tree.tag != "osm":
            raise ValueError(f"Not OSM: {name}")
    result = {"verified_files": len(manifest), "input_hashes_match": True, "source_unchanged": True}
    return result

def audit(input_path, output, python, strict=False):
    tools = module_path("map-tools")
    args = [python, "-X", "utf8", tools / "scripts/check_map_fields.py", "--profile", "shared-review",
            "--output", output / "audit.json", Path(input_path).resolve()]
    if strict:
        args.append("--strict")
    status = command(args, output / "audit.log", accepted=(0, 1))
    command([python, "-X", "utf8", tools / "scripts/render_map_audit.py", output / "audit.json",
             "--output", output / "audit.html"], output / "render.log")
    return status

def run_example(output, python):
    module_path("codec")
    module_path("map-tools")
    identity = verify_example()
    args = [python, "-m", "lanelet2_map.pipeline", "--osm", EXAMPLE / "input/converter_input.osm",
            "--config", EXAMPLE / "input/configs.json", "--policy", EXAMPLE / "input/map_generation_policy.json",
            "--output-dir", output / "forward"]
    command(args, output / "forward.log")
    command([python, "-m", "lanelet2_map.reverse", "--map-json", output / "forward/decoded_map.json",
             "--policy", output / "forward/map_generation_policy.json", "--original-osm", EXAMPLE / "input/converter_input.osm",
             "--boundary-merge-tolerance-m", "0.5", "--output-dir", output / "reverse"], output / "reverse.log")
    command([python, "-m", "lanelet2_map.pipeline", "--osm", output / "reverse/reconstructed_lanelet2.osm",
             "--config", output / "reverse/reconstructed_config.json", "--policy", output / "forward/map_generation_policy.json",
             "--output-dir", output / "second_forward"], output / "second_forward.log")
    (output / "fresh_audit").mkdir()
    raw_status = audit(output / "forward/decoded_map.json", output / "fresh_audit", python)
    (output / "candidate_audit").mkdir()
    candidate_status = audit(EXAMPLE / "expected/maneuvers_candidate/map.json", output / "candidate_audit", python)
    command([python, ROOT / "tools/verify_candidate_codec.py", "--output-dir", output / "candidate_codec"], output / "candidate_codec.log")
    forward = read(output / "forward/validation_report.json")
    second = read(output / "second_forward/validation_report.json")
    candidate = read(output / "candidate_codec/result.json")
    result = {
        "example_identity": identity,
        "forward_structure_valid": forward["structural_validation"]["valid"],
        "forward_codec_equivalent": forward["codec_roundtrip"]["equivalent"],
        "forward_geometry_equivalent": forward["geometry_roundtrip"]["equivalent"],
        "second_forward_structure_valid": second["structural_validation"]["valid"],
        "second_forward_codec_equivalent": second["codec_roundtrip"]["equivalent"],
        "unmerged_reconstruction_hex_fixed_point": (output / "forward/generated_map.MAP").read_text().strip() == (output / "second_forward/generated_map.MAP").read_text().strip(),
        "shared_boundary_export": "reverse/reconstructed_lanelet2_shared.osm; a separate geometry cleanup, not the byte fixed-point input",
        "fresh_generated_field_audit_exit": raw_status,
        "reviewed_candidate_field_audit_exit": candidate_status,
        "reviewed_candidate_codec": candidate,
        "input_files_unchanged_after_run": verify_example()["input_hashes_match"],
        "scope": "Mapping-to-MAP run in an isolated converter environment. Imagery processing and manual drawing are separate stages. Warnings, raw-generation omissions and external truth remain review items. No values are automatically repaired."
    }
    write(output / "run_summary.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    # Findings remain visible even when numerical conversion checks pass.
    numerical = all(result[k] for k in ("forward_structure_valid", "forward_codec_equivalent", "forward_geometry_equivalent",
                                        "second_forward_structure_valid", "second_forward_codec_equivalent", "unmerged_reconstruction_hex_fixed_point", "input_files_unchanged_after_run"))
    return 0 if numerical and candidate["byte_identical_to_candidate"] and not raw_status and not candidate_status else 1

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("status", help="Show pinned modules and local initialization state")
    bootstrap = sub.add_parser("bootstrap", help="Fetch recorded submodule commits; does not install packages")
    bootstrap.add_argument("--module", choices=("all", "imagery", "map-tools", "codec"), default="all")
    sub.add_parser("verify-example", help="Check example hashes without external packages")
    review = sub.add_parser("audit", help="Read-only shared-review audit and offline HTML")
    review.add_argument("--input", type=Path, default=EXAMPLE / "expected/maneuvers_candidate/map.json")
    review.add_argument("--output-dir", required=True)
    review.add_argument("--python", default=sys.executable)
    review.add_argument("--strict", action="store_true")
    run = sub.add_parser("run-example", help="Forward, decode, reconstruct, second forward, audits, candidate codec")
    run.add_argument("--output-dir", required=True)
    run.add_argument("--python", default=sys.executable)
    args = parser.parse_args()
    try:
        if args.action == "status":
            result = read(ROOT / "workflow/modules.lock.json")
            for item in result["modules"]:
                try: module_path(item["name"]); item["local_state"] = "pinned and clean"
                except (ValueError, subprocess.CalledProcessError) as exc: item["local_state"] = str(exc)
            print(json.dumps(result, indent=2)); return 0
        if args.action == "bootstrap":
            lock = read(ROOT / "workflow/modules.lock.json")
            paths = [x["path"] for x in lock["modules"] if args.module in ("all", x["name"])]
            command(["git", "submodule", "update", "--init", "--", *paths])
            for x in lock["modules"]:
                if x["path"] in paths: module_path(x["name"])
            return 0
        if args.action == "verify-example":
            print(json.dumps(verify_example(), indent=2)); return 0
        if args.action == "audit":
            module_path("map-tools")
            return audit(args.input, fresh_output(args.output_dir), args.python, args.strict)
        if args.action == "run-example":
            module_path("map-tools"); module_path("codec")
            return run_example(fresh_output(args.output_dir), args.python)
    except (ValueError, OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"Workflow error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
