# Main–Pauline V13 example

[简体中文](README.zh-CN.md) | **English**

This is the final manually reviewed Main–Pauline V13 map, selected as the real map input and validation case for the consolidated HD Map workflow. Main–Stadium is a separate historical presentation case. Original files remain unchanged.

## Select the correct files

| Path | Purpose |
|---|---|
| `input/source_lanelet2.osm` | Final user-drawn V13, for review in JOSM |
| `input/converter_input.osm` | Compatibility input from the same saved run; subtype normalization on 12 internal lanelets, with identical node coordinates |
| `input/configs.json` | Matching coordinate origin and 2D policy |
| `input/map_generation_policy.json` | Actual site policy used by the saved run, including test IDs, lane assignments and recorded connections |
| `reference/historical_forward/` | Historical forward JSON/HEX and reports, before 11 lane-level maneuver additions |
| `expected/maneuvers_candidate/` | Later candidate JSON/HEX with 11 vehicle lane maneuver additions, native decoded JSON, and historical verification |
| `expected/reconstruction/` | Reconstruction of that candidate, the shared-boundary export, and historical verification |
| `provenance/` | Source paths and SHA-256 hashes, package checks, and current JSON/HTML audit results |

Open `input/source_lanelet2.osm` to inspect the drawing, `expected/maneuvers_candidate/map.json` to review the final message candidate, and `expected/reconstruction/reconstructed_lanelet2_shared.osm` to view the reconstructed shared-boundary result.

## Run from the converter repository

This example is included in the integrated HDMapCreater branch. Use the root README for unified commands. The direct module commands below apply after copying this folder to `examples/main_pauline_v13/` in the standalone converter repository. Run the following commands from that repository root using Python 3.10+. Use a new output directory for each run; retain `input`, `reference`, and `expected` unchanged.

JSON auditing requires neither Lanelet2 nor the codec:

```bash
python -X utf8 scripts/check_map_fields.py --profile shared-review --output work/main_pauline_v13_review_01/audit.json examples/main_pauline_v13/expected/maneuvers_candidate/map.json
python -X utf8 scripts/render_map_audit.py work/main_pauline_v13_review_01/audit.json --output work/main_pauline_v13_review_01/audit.html
```

For conversion, prepare the Linux/WSL environment, Lanelet2 and compatible codec according to the converter installation guide:

```bash
python -m lanelet2_map.pipeline --osm examples/main_pauline_v13/input/converter_input.osm --config examples/main_pauline_v13/input/configs.json --policy examples/main_pauline_v13/input/map_generation_policy.json --output-dir work/main_pauline_v13_forward_01
python -m lanelet2_map.reverse --map-json work/main_pauline_v13_forward_01/decoded_map.json --policy work/main_pauline_v13_forward_01/map_generation_policy.json --original-osm examples/main_pauline_v13/input/converter_input.osm --boundary-merge-tolerance-m 0.5 --output-dir work/main_pauline_v13_reverse_01
```

The 0.5 m merge tolerance is a historical project choice, not an SAE limit. The historical converter revision was `89a5d50e70f88745400d1fb12068ad45d0848a54`. The independent converter has subsequent changes; these are current-interface commands, not a promise of byte-identical historical HEX reproduction.

The later 11 lane-level maneuver additions were a separate MAP data edit, not an OSM edit. Re-exporting the original map does not automatically reproduce that candidate. Package checks confirm that exactly those 11 `maneuvers` fields were added relative to the saved generated JSON. The candidate HEX contains 807 bytes. Compare structure, geometry, field content, and encoded bytes separately.

## Results and limitations

On 2026-12-07, `shared-review` on the local converter documentation branch `7b147d7` reported **0 ERROR, 13 WARNING, 9 INFO** for the candidate. See `provenance/candidate_audit_20261207.*`. This is not warning-free deployment acceptance.

- The MAP contains 19 paths: 11 vehicle lanes, 5 bicycle lanes and 3 crosswalks, with 12 connections.
- Intersection ID `1` is a local test assignment. Nine connections use signal group zero and three omit it; actual control mappings remain unconfirmed. Do not invent group IDs.
- Straight-ahead permissions on four egress lanes follow the previously agreed project convention, not independent field verification.
- Preserve existing bicycle segments and drawn parking movements. Do not invent undrawn cycling junction links or parking-lot internal roads.
- The historical whole-loop summary has `all_checks_passed=false`, with `shared_stop_nodes` failing. A successful historical byte fixed point does not remove that limitation.
- Current checks cover copied-file identity, source coordinate equality, candidate differences, local references, and selected JSON fields. The complete Lanelet2/HEX loop and VSIM/SRMAuth were not rerun.

## Satellite data and installers

No satellite imagery, DEM, installers, or private dependency source is included. Obtain imagery separately under its license and follow the bilingual `satellite_lanelet2` guide. The sample conversion and audit can run without a satellite basemap; JOSM can open the OSM directly. For an imagery overlay, configure the user's own GeoTIFF or local tile service as described by the imagery module.

The integrated root pins module versions and records an isolated-environment run. This is still a research example with unresolved field information; see the root validation record.
