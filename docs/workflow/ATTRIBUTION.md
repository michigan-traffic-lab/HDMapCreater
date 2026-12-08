# Code ownership, data sources and distribution

## Existing work retained

- **HDMapCreater** and its OSM/CommonRoad/JOSM drawing procedure are Michigan Traffic Lab's existing project. The original drawing scripts and four procedure pages remain unchanged on this integration branch. The old README is preserved as `docs/UPSTREAM_README.md` with its relative links adjusted for its new directory.
- **PyV2XLib_ASN:** the original MAP encoder/decoder, ASN.1 bindings and underlying UPER implementation are upstream work. The fork includes the previously recorded dictionary-compatibility changes. It is referenced as a pinned dependency, not copied here and claimed as newly authored.
- **satellite_lanelet2:** retained imagery inspection, orthorectification/calibration and true-colour code. Its source/data references, coordinate assumptions and accuracy limits remain applicable.
- **lanelet2-map-tools:** independently maintained Lanelet2/MAP mapping, reconstruction and field audit. The integration does not reimplement its geometry algorithms or silently alter its audit policy.
- **This branch:** module pins, unified commands, example assembly, bilingual workflow instructions, integration tests and verification records. Original authorship and histories are retained by submodules. Repository visibility and availability do not expand a dependency's license or access permissions.

## Main–Pauline example

The final user-reviewed V13 source is copied byte-for-byte. The compatibility OSM is a separately named historical input: 12 internal subtype labels are normalized; source node coordinates are identical. MAP results before and after the 11 manually reviewed maneuver additions have different version identities. The known shared-stop-node failure and unknown control mappings are retained.

The example was prepared from the user's local drawing/verification records. For OSM-derived context preserve **© OpenStreetMap contributors** and the applicable [OpenStreetMap copyright/data terms](https://www.openstreetmap.org/copyright). Preserve any additional source metadata in the OSM and the original project. This branch does not declare all source imagery or third-party standards to be newly licensed material.

No satellite TIFFs, terrain caches, installers, proprietary standard PDFs, credentials, or source copies of private codec modules are added to the public repository. Gitlinks reference modules at their own origins; readers must obtain legitimate access. No new blanket license is assigned to the existing upstream project, whose repository-level license must be assessed from its original materials.

## 中文说明

原始制图流程、消息编解码及 ASN.1 绑定保留上游归属；我们新增的转换／审查与本分支的整合入口分别标明。子模块保留原提交历史，不把引用代码改称为从零开发。

V13 原图不覆盖，兼容输入和动作候选分别命名；保留 OSM 来源说明、测试路口号、未知信号组和历史未通过项。本仓库不上传大幅许可影像、地形缓存、软件安装包、标准 PDF 或凭据。模块原有访问权限和使用条件继续适用。
