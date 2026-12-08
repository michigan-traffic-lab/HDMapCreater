# Integration verification, 2026-12-07

## Reproducible scope

This is an integration branch over upstream `172b227`, with the three commits in `workflow/modules.lock.json`. It preserves existing algorithms and records their actual behavior. Numerical conversion, field completeness, image alignment, manual drawing and receiver acceptance are separate claims.

### New converter environment

A new Ubuntu-22.04 WSL virtual environment was created without reusing packages from the old converter environment. Installed from the pinned module sources:

| Component | Recorded version |
|---|---|
| Python | 3.10.12 |
| lanelet2 | 1.2.3 |
| pycrate | 0.8.1 |
| pyv2xlib | 0.1.0, pinned codec source |
| lanelet2-map-tools | 0.1.0, pinned independent tool source |

`requirements-converter.txt` constrains external dependency versions. The source commits, rather than package version labels alone, identify the two local packages.

### Actual V13 run

The unified entry point was run on the supplied compatibility OSM, matching origin configuration and site policy. The original V13 node coordinates are unchanged; 12 internal lanelet subtype labels are normalized only in the separately named compatibility input.

| Check | Result |
|---|---|
| Example input and reference hashes | Match |
| Source/compatibility node coordinates | Identical |
| Forward MAP structure | Pass |
| Generated MAP → UPER → decoded dictionary | Equivalent |
| Forward source path geometry | Within the module's quantization tolerance |
| MAP → Lanelet2 reconstruction | Completed; reports retained |
| Unmerged reconstruction → second MAP | Structure and codec checks pass |
| Unmerged reconstruction HEX fixed point | Identical bytes |
| Saved reviewed candidate encode/decode | Equivalent dictionary |
| Saved reviewed candidate re-encode | Exact same 807-byte payload |
| Candidate decoded dictionary encoded again | Exact same bytes |
| Example input hashes after execution | Unchanged |

The shared-boundary export is a separate output. During the first integration diagnostic we deliberately observed that re-exporting that cleanup result changed the HEX. This is expected when cleanup moves boundaries/centrelines. The final fixed-point test therefore explicitly uses `reconstructed_lanelet2.osm`, not `reconstructed_lanelet2_shared.osm`. It does not make a lossless claim for boundary cleanup.

### Field audits remain separate

Both audits use the same pinned `shared-review` rules:

| Input | ERROR | WARNING | INFO |
|---|---:|---:|---:|
| Freshly generated/decoded V13 | 4 | 13 | 9 |
| Previously reviewed maneuver candidate | 0 | 13 | 9 |

The four fresh-generation errors are the missing egress lane-level maneuver fields on MAP lanes **3, 8, 9 and 17**. The current converter summarizes ingress actions from known outgoing connections but does not infer those egress fields. The candidate includes the four previously agreed straight-ahead values and the seven reviewed ingress additions. Its difference from the historical forward JSON is exactly the 11 added `maneuvers` fields. This branch does not silently add them to newly generated data or change the checker to hide them.

`run-example` consequently returns **1** for review findings even though the numerical checks succeed. `audit` of the candidate returns 0 without `--strict`; it is not warning-free deployment acceptance. Explicit invalid data/reference errors remain errors even when the parent field is optional. The current code/profile, rather than a simplified slide classification, determines exact severity.

### Image processing

The pinned imagery checkout is run using the existing Windows QGIS 3.44.15 runtime and the original licensed scene. A previously prepared DEM cache is copied into the new checkout and checked against its recorded SHA-256. Full RPC/DEM orthorectification, relative translation and the QGIS output/reopen checks are rerun into a new checkout-local output directory. Measured RGB/PAN processing uses that new parent output. Machine-readable results are summarized in `verification_record.json` after completion.

This is **not** a new QGIS installation, a new DEM download/vertical transformation, an independent satellite acquisition, or an independent field survey. The large outputs are local ignored files and are not published. Existing historical image evidence remains in the imagery module. The 0.31 m value is relative to selected manual Google reference points, not surveyed absolute accuracy.

### Delivery tests and public CI

Six standard-library tests cover example identity, recorded target references, the exact reviewed data delta, safe output handling, hash failure behavior and help without conversion dependencies. They can run without private modules. Public CI is limited to these tests and example hashes; it is not evidence of a cloud codec/imagery run.

## Remaining deployment reviews

- The example uses intersection ID `1`, a local test assignment, not an official published identity.
- Nine connections contain `signalGroup: 0`; three omit signalGroup. Actual lane/movement-to-controller/SPaT mapping is unconfirmed.
- Egress straight-ahead values are a reviewed project convention, not independent field verification.
- The example is 2D and has no surveyed node elevations or verified site speed-limit data. Optional absence is not automatically an encoding failure.
- Preserve drawn bicycle segments. Do not invent cycling intersection links or parking-lot interior roads that were not drawn/confirmed.
- The historical full-loop record has `all_checks_passed=false` for `shared_stop_nodes`; it is retained in the example. This branch neither erases that finding nor equates a byte fixed point with stop-node acceptance.
- VSIM/SRMAuth and actual controller operation are not run or accepted here.

## 中文结论

新的隔离转换环境已实际跑通正向、编解码、重建和未合并边界版的字节固定点；已有人工动作候选可重编码为相同 807 字节。重新生成 MAP 的四条出口动作仍由检查器指出，保留“4 个 ERROR”与候选“0 个 ERROR”的差别，不自动修补或假称全部通过。

公共边界整理可能移动几何，与字节固定点测试分开。影像在已有 QGIS 环境、原始许可资料和哈希核对的准备 DEM 上复跑；未重新安装 QGIS、未重新取得 DEM，也不代替现场核查。信号映射、测试路口号、未绘制连接和历史停止节点问题继续保留。
