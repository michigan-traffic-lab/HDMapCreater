# Satellite processing and handoff

[English workflow](../../README.md) / [中文总说明](../../README.zh-CN.md)

## English

The imagery module is pinned at `8392da6`. Read its [English overview](../../modules/imagery/README.en.md), [RPC/DEM method](../../modules/imagery/docs/04_RPC_DEM正射与复现.md), [colour method](../../modules/imagery/reports/true_color/README.md) and [JOSM loading instructions](../../modules/imagery/docs/05_JOSM黑白和彩色底图.md). Detailed historical processing notes are primarily Chinese; the steps below explain the handoff in English.

### Inputs, environment and source identity

Use the official [QGIS distribution](https://qgis.org/download/) and [JOSM distribution](https://josm.openstreetmap.de/); installers are not part of this repository. The recorded imagery runtime is Windows QGIS 3.44.15 with its Python/GDAL/PROJ/NumPy/SciPy environment, separate from the Linux conversion venv.

For the recorded scene you need:

1. The licensed PAN and MUL TIFF tiles, their RPB RPC coefficients, TIL layout and IMD band description. Image screenshots are not a substitute.
2. The scene inventory and input hashes in `modules/imagery/reports/source_inventory.json`, with an accurate local source location. The original processing code deliberately verifies this scene's hashes and layout; it is not a generic importer for arbitrary satellite datasets.
3. The DEM and formal vertical/horizontal transformation grids specified by `modules/imagery/data/control_points/ortho_v1/external_sources.json`. Follow `tools/fetch_ortho_data.py` and `tools/ortho_dem.py` in that module for preparation, retaining URL/hash/coordinate-reference records. The input DEM is distinct from its WGS84 ellipsoid-height prepared result.
4. Reviewed control-point data and the recorded B/D/E calibration versus C/F/G held-out selection. Do not refit using the held-out points and still call them independent checks.

The repository contains code, small provenance/configuration records and previews, not the licensed scene or large terrain caches. On another machine, reconcile scene locations, cached resources and QGIS executable location before processing. Retain a separate local configuration/change record; do not silently substitute a different image or terrain file under an old hash. Missing external data is a missing input, not a request to synthesize roads or colours.

### Existing processing entry points

Run in PowerShell from the integrated repository root. Replace `$qgisPython` with your installed QGIS Python launcher; this is an application path, not a bundled installer:

```powershell
$qgisPython = 'D:\Program Files\QGIS 3.44.15\bin\python-qgis-ltr.bat'
# Check original imagery/RPC first; each RunId must be new.
& .\modules\imagery\tools\run_ortho.ps1 -Stage audit -RunId delivery_audit_01 -QgisPython $qgisPython
# After source DEM and transformation caches are available:
& .\modules\imagery\tools\run_ortho.ps1 -Stage dem -RunId dem_hae_03 -QgisPython $qgisPython
& .\modules\imagery\tools\run_ortho.ps1 -Stage full -RunId ortho_final_01 -DemRun dem_hae_03 -QgisPython $qgisPython
# colour_v1.json points at the recorded parent names above:
& .\modules\imagery\tools\run_color.ps1 -Stage full -RunId color_full_01 -QgisPython $qgisPython
```

The colour wrapper's actual parameter names are shown by `Get-Help .\modules\imagery\tools\run_color.ps1 -Detailed`. The original scene configuration uses `dem_hae_03` and `ortho_final_01`. On a new checkout those names must not already exist; for another run retain the old outputs, choose new names and explicitly update the parent-run configuration in a local working copy. Never overwrite the recorded parents to make a command succeed.

### What each step achieves

- Mosaic/layout handling organizes the source tiles; it does not itself solve position errors.
- RPC + DEM orthorectification maps imagery to a ground grid. A single calibration translation is then estimated from the calibration points.
- Colour uses measured MUL bands R=5/G=3/B=2. MUL uses its own RPC and the same terrain/calibration, then aligns to the calibrated PAN grid. PAN detail is combined with measured RGB by the recorded numerical method; no AI colouring or generated ground objects are used.
- Inspect `validation.json`, `run_manifest.json`, source/output hashes and the resulting QGIS project/GeoTIFF. An output file existing is not sufficient evidence of correct geometry.
- The historical 0.31 m metric is relative held-out alignment to manually selected Google reference coordinates. It is not surveyed absolute accuracy or proof that every ground feature has that error.

### Hand off to drawing and conversion

Load the calibrated GeoTIFF in QGIS or use the module's local XYZ service in JOSM. The recorded image service uses localhost and may require the retained full-scene output; cloning code alone does not create tiles. Use the module's JOSM guide and confirm the service is running. Then reuse HDMapCreater's four existing drawing pages. The human-reviewed OSM and matching coordinate origin/site policy form the next machine-readable inputs. Do not treat an imagery preview as the OSM input.

### What was rerun for this delivery

See [VALIDATION.md](VALIDATION.md) for actual results. The conversion environment is newly created. The image run uses the existing installed QGIS runtime and the already prepared, hash-checked DEM cache; it is not a new QGIS installation, new DEM acquisition or an independent field survey. The original user drawings are supplied unchanged, not re-drawn automatically. No imagery/DEM outputs or installers are pushed to the integration repository.

## 中文要点

影像模块固定代码版本，保留原有方法，不重复实现。原始 PAN／MUL、RPB／TIL／IMD、DEM、转换网格及控制点是实际输入，不能用截图替代。本仓库不上传安装包和大幅许可影像；QGIS 与 JOSM 从官方来源取得。

先核对资料／RPC，再准备 DEM 高程基准，做整景正射及共同平移，最后结合实测 RGB 和 PAN 细节。PowerShell 命令见上，路径按本机安装位置设置；既有 RunId 不覆盖，彩色处理的父正射版本在 `config/color_v1.json` 中明确固定。

看到文件不等于检查完成，应核对清单、留出点结果、坐标和来源哈希。0.31 m 是相对人工 Google 参考点的指定统计，不是现场测绘认证。用 QGIS 或本地 JOSM 底图服务查看，再沿用原 HDMapCreater 人工制图流程；交接的是 OSM、原点配置、策略及未确认事项。

本次转换环境是新建的；影像采用已有 QGIS 环境及哈希核对的 DEM 缓存。实际复跑范围及未完成的外部核实，按验证说明记录，不把它说成从空白电脑到现场验收全部完成。
