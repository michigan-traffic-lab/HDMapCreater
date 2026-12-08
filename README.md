# HDMapCreater: imagery, Lanelet2, MAP and validation

**English** | [简体中文](README.zh-CN.md)

This branch assembles the existing HDMapCreater drawing procedure and three pinned modules:

```text
Satellite TIFF + RPC + DEM → calibrated basemap
  → manual drawing/review in JOSM → Lanelet2 OSM
  ↔ J2735 MAP dictionary ↔ existing UPER codec / HEX
  → read-only field audit + offline HTML report
```

The bundled **Main–Pauline V13** is the final user-drawn example. Start at Lanelet2 without obtaining satellite data first. This is a research example with known review items, not a field-validated deployment. [Recorded verification](docs/workflow/VALIDATION.md) separates numerical success from unresolved information.

## 1. Get the branch and pinned modules

Install Git and Python 3.10+. Conversion uses Ubuntu/WSL Python 3.10; Windows Python can run hash checks and JSON audits. In Ubuntu/WSL:

```bash
git clone --branch feature/hdmap-workflow-integration https://github.com/michigan-traffic-lab/HDMapCreater.git
cd HDMapCreater
python3 tools/hdmap_workflow.py verify-example
```

Success: `input_hashes_match` is `true`. No conversion dependencies are needed yet. Run subsequent commands from this repository root. In Windows, use the available `python` command. In WSL, `D:\Map` is `/mnt/d/Map`; do not pass an unchanged Windows path to a Linux command.

Each module requires its own GitHub access. A public integration repo does not grant private dependency access. If Git says `Repository not found`, check your account's access and authenticate through your normal Git setup. Do not put credentials in committed commands or configs.

```bash
python3 tools/hdmap_workflow.py bootstrap
python3 tools/hdmap_workflow.py status
```

Success: all three modules show `pinned and clean`. Submodules preserve their histories and authorship; exact commits are in [modules.lock.json](workflow/modules.lock.json). Do not use `git submodule update --remote` for a recorded run.

| Module | Role | Commit |
|---|---|---|
| [satellite_lanelet2](modules/imagery) | Inspection, RPC/DEM orthorectification, relative calibration, measured RGB/PAN display | `8392da6` |
| [lanelet2-map-tools](modules/map-tools) | Lanelet2 ↔ MAP, reconstruction, read-only JSON audit | `7b147d7` |
| [PyV2XLib_ASN](modules/codec) | Existing project-dictionary ↔ UPER codec and ASN.1 bindings | `82bbab8` |

The codec has the same code as tested revision `89a5d50`; only its bilingual READMEs changed. See [ownership and data notes](docs/workflow/ATTRIBUTION.md).

## 2. Inspect the map and audit the saved candidate

In JOSM select **File → Open**, then `examples/main_pauline_v13/input/source_lanelet2.osm`. No satellite basemap is required. The example also contains the matching compatibility input, origin config, policy, saved MAP candidate and reconstruction. [File guide](examples/main_pauline_v13/README.md).

JSON auditing needs only the map-tools submodule and Python's standard library:

```bash
python3 tools/hdmap_workflow.py audit --output-dir work/candidate_review_01
```

Open `work/candidate_review_01/audit.html` in a browser. JSON and logs are beside it. The recorded candidate result is **0 ERROR, 13 WARNING, 9 INFO**, not warning-free acceptance. For another supported MAP JSON, add `--input /absolute/path/to/map.json`.

Use a new output directory every time: use `_02` if `_01` exists. Inputs, expected results and previous runs are not overwritten. The checker reports issues and does not fill values or edit the map. `--strict` additionally blocks on warnings.

## 3. Run Lanelet2 → MAP → decode → Lanelet2

Use a new Ubuntu/WSL Python 3.10 environment, separate from QGIS/CommonRoad:

```bash
python3 -m venv .venv-converter
source .venv-converter/bin/activate
python -m pip install -c requirements-converter.txt ./modules/codec ./modules/map-tools
python tools/hdmap_workflow.py run-example --output-dir work/v13_run_01
```

The command performs forward conversion, UPER encode/decode, reconstruction, a second conversion of the **unmerged** reconstruction, field audits, and a byte check of the saved reviewed candidate. No data repair is applied automatically.

| Output under `work/v13_run_01/` | Inspect with |
|---|---|
| `forward/generated_map.json`, `forward/decoded_map.json` | VS Code: fields and node paths |
| `forward/generated_map.MAP` | HEX text of actual bytes; `.MAP` is the filename extension |
| `reverse/reconstructed_lanelet2.osm` | JOSM, before boundary cleanup; used for the byte fixed-point test |
| `reverse/reconstructed_lanelet2_shared.osm` | JOSM, separate shared-boundary cleanup that may move geometry |
| `fresh_audit/audit.html`, `candidate_audit/audit.html` | Browser: new generation and saved candidate, separately |
| `candidate_codec/result.json` | Candidate dictionary/byte checks, including the saved 807-byte payload |
| `run_summary.json`, `*.log` | Summary and diagnostics |

**Expected exit: 1 for this example.** Numerical checks pass, but the new generation still lacks four egress lane-level maneuver fields under the selected profile: **4 ERROR, 13 WARNING, 9 INFO**. The saved reviewed candidate includes those previously agreed values: **0 ERROR, 13 WARNING, 9 INFO**. Do not replace a field-review failure with “codec passed.” Exit 2 means an environment/input/output problem; inspect the message and logs. [Detailed interpretation](docs/workflow/VALIDATION.md).

For a direct module call:

```bash
python -m lanelet2_map.pipeline --osm examples/main_pauline_v13/input/converter_input.osm --config examples/main_pauline_v13/input/configs.json --policy examples/main_pauline_v13/input/map_generation_policy.json --output-dir work/custom_forward_01
```

For another site, supply its own reviewed OSM, `origin.lat` / `origin.lon` config and policy. Do not reuse the example's test ID and unknown control mapping as real deployment assignments.

## 4. Start earlier: imagery and manual drawing

**No installers, satellite TIFFs, DEMs or private library source copies are bundled.** Use official QGIS/JOSM distributions, obtain licensed imagery and terrain/transformation data, and follow [the imagery handoff](docs/workflow/IMAGERY.md). It lists required inputs, existing processing entry points, output checks and this delivery's reproduction boundary.

Then reuse the original drawing sequence: [download OSM](docs/download_osm_map.md) → [edit topology](docs/edit_topology.md) → [fine-tune geometry](docs/fine_tune.md) → [verify output](docs/verification.md). This is human drawing/review, not automatic extraction of all lanes from pixels. Retain the imagery version, reviewed OSM, coordinate config, site policy and unconfirmed items. The final V13 is supplied; screenshots are not executable inputs that recreate all old manual edits.

## 5. Validation, tests and release limits

Checks cover required structure/types/ranges, required children of supplied optional structures, references, project-required information and optional functional data. `signalGroup: 0` is unknown and needs review; `delta.x: 0` is valid zero displacement. Actual severity comes from pinned code and the `shared-review` profile, not from slide colors. ERROR blocks, WARNING blocks with `--strict`, INFO does not block. [Current rules](modules/map-tools/docs/map-field-audit.md).

```bash
python3 -m unittest discover -s tests -v
```

The public CI job checks these delivery tests and example hashes, without private submodules. It does not claim codec or imagery validation. The conversion chain was exercised separately in a new WSL environment. [Verification record](docs/workflow/VALIDATION.md).

Known limits: local test ID `1`, unresolved signal groups, absent surveyed elevation/verified speed limits, undrawn cycling links, and a historical shared-stop-node failure. Shared-boundary cleanup is separate from the byte fixed-point promise. VSIM/SRMAuth and actual controller mapping are unverified.

## Version management

Work is isolated on `feature/hdmap-workflow-integration`; upstream `master` drawing code is retained. [Original README](docs/UPSTREAM_README.md), [pins](workflow/modules.lock.json), [V13 hashes](examples/main_pauline_v13/files.sha256.json) and [attribution](docs/workflow/ATTRIBUTION.md) preserve provenance. To return to the original workflow, retain uncommitted work and switch a clean checkout to `master`. Reproduce an integration by checking out its exact commit and running `git submodule update --init`.
