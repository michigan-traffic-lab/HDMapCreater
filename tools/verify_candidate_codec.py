"""Verify the saved reviewed candidate using the existing codec, without edits."""
import argparse
import json
from pathlib import Path
from lanelet2_map.validation import encode_decode_map, compare_codec_roundtrip

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    out = Path(args.output_dir).resolve()
    if any((ROOT / p) == out or ROOT / p in out.parents for p in ("examples", "modules", "workflow", "docs")):
        raise ValueError("Choose an output outside tracked input folders")
    out.mkdir(parents=True, exist_ok=False)
    source = ROOT / "examples/main_pauline_v13/expected/maneuvers_candidate"
    original = json.loads((source / "map.json").read_text(encoding="utf-8"))
    encoded, decoded = encode_decode_map(original)
    first = compare_codec_roundtrip(original, decoded)
    encoded_again, _ = encode_decode_map(decoded)
    result = {"dictionary_equivalent": first["equivalent"], "differences": first["differences"],
              "byte_identical_to_candidate": bytes.fromhex(encoded) == bytes.fromhex((source / "map.hex").read_text(encoding="utf-8-sig")),
              "second_encode_byte_identical": bytes.fromhex(encoded) == bytes.fromhex(encoded_again),
              "encoded_bytes": len(bytes.fromhex(encoded)), "modified_input": False}
    (out / "decoded_map.json").write_text(json.dumps(decoded, indent=2) + "\n", encoding="utf-8")
    (out / "map.hex").write_text(encoded + "\n", encoding="ascii")
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if not all(result[k] for k in ("dictionary_equivalent", "byte_identical_to_candidate", "second_encode_byte_identical")):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
