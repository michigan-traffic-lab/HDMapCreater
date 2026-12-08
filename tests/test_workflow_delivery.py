"""Delivery checks use only the standard library; the codec is tested separately."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("workflow", ROOT / "tools/hdmap_workflow.py")
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)

class DeliveryTests(unittest.TestCase):
    def test_case_is_complete_and_unchanged(self):
        self.assertTrue(workflow.verify_example()["input_hashes_match"])

    def test_output_cannot_overwrite_inputs_or_existing_runs(self):
        for p in [ROOT / "examples/unsafe-output", ROOT / "modules/unsafe-output"]:
            with self.assertRaises(ValueError): workflow.fresh_output(p)
            self.assertFalse(p.exists())
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError): workflow.fresh_output(tmp)

    def test_saved_candidate_only_adds_reviewed_maneuvers(self):
        base = workflow.read(workflow.EXAMPLE / "reference/historical_forward/generated_map.json")
        candidate = workflow.read(workflow.EXAMPLE / "expected/maneuvers_candidate/map.json")
        old = {l["laneID"]: l for l in base["intersections"][0]["laneSet"]}
        count = 0
        for lane in candidate["intersections"][0]["laneSet"]:
            before = old[lane["laneID"]]
            if "maneuvers" not in before and "maneuvers" in lane:
                lane.pop("maneuvers"); count += 1
            self.assertEqual(before, lane)
        self.assertEqual(11, count)
        self.assertEqual(base, candidate)

    def test_every_recorded_target_exists(self):
        candidate = workflow.read(workflow.EXAMPLE / "expected/maneuvers_candidate/map.json")
        lanes = candidate["intersections"][0]["laneSet"]
        ids = {l["laneID"] for l in lanes}
        self.assertEqual(len(ids), len(lanes))
        self.assertTrue(all(c["connectingLane"]["lane"] in ids for l in lanes for c in l.get("connectsTo", [])))

    def test_hash_failure_is_not_silently_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp); (path / "files.sha256.json").write_text(json.dumps({"missing.osm": "0"*64}))
            original = workflow.EXAMPLE
            try:
                workflow.EXAMPLE = path
                with self.assertRaises(ValueError): workflow.verify_example()
            finally:
                workflow.EXAMPLE = original

    def test_help_does_not_require_modules_or_conversion_packages(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools/hdmap_workflow.py"), "--help"], capture_output=True, text=True)
        self.assertEqual(0, result.returncode)
        self.assertIn("verify-example", result.stdout)

if __name__ == "__main__":
    unittest.main()
