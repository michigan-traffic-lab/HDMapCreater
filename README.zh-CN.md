# HDMapCreater：影像、Lanelet2、MAP 与验证

[English](README.md) | **简体中文**

本分支将已有 HDMapCreater 绘图流程和三个固定版本模块组织为统一入口：

```text
卫星 TIFF＋RPC＋DEM → 校准底图
  → JOSM 人工绘制／审阅 → Lanelet2 OSM
  ↔ J2735 MAP 字典 ↔ 已有 UPER 编解码器／HEX
  → 只读字段检查＋离线 HTML 报告
```

提供最后人工绘制的 **Main–Pauline V13** 实例，可从 Lanelet2 开始运行，无需先取得卫星影像。这是保留待核实事项的研究示例，不是现场验收图。[验证记录](docs/workflow/VALIDATION.md) 分开说明数值检查与信息完整性。

## 1．取得分支和固定模块

准备 Git、Python 3.10+。转换使用 Ubuntu／WSL Python 3.10；Windows Python 可以运行哈希和 JSON 检查。在 Ubuntu／WSL 执行：

```bash
git clone --branch feature/hdmap-workflow-integration https://github.com/michigan-traffic-lab/HDMapCreater.git
cd HDMapCreater
python3 tools/hdmap_workflow.py verify-example
```

成功标志：`input_hashes_match` 为 `true`，此时无需转换依赖。后面的命令均从仓库根目录运行。Windows 中可用 `python`；WSL 中 `D:\Map` 对应 `/mnt/d/Map`，不要直接混用路径。

模块各自需要 GitHub 访问权限；总仓库公开不代表私有依赖自动开放。若提示 `Repository not found`，先确认账号权限，再按通常方式登录 Git；不要将凭据写入待提交文件。

```bash
python3 tools/hdmap_workflow.py bootstrap
python3 tools/hdmap_workflow.py status
```

成功标志：三个模块均为 `pinned and clean`。子模块保留历史和归属，[modules.lock.json](workflow/modules.lock.json) 固定实际版本；复现时不要用 `git submodule update --remote`。

| 模块 | 作用 | 固定提交 |
|---|---|---|
| [satellite_lanelet2](modules/imagery) | 影像检查、RPC／DEM 正射、相对校准、实测 RGB＋PAN 显示 | `8392da6` |
| [lanelet2-map-tools](modules/map-tools) | 双向转换、重建及只读 JSON 审查 | `7b147d7` |
| [PyV2XLib_ASN](modules/codec) | 已有项目字典与 UPER 编解码、ASN.1 绑定 | `82bbab8` |

编解码固定提交与已测代码版本 `89a5d50` 只差两份 README，源码相同。保留上游来源，见[归属与数据说明](docs/workflow/ATTRIBUTION.md)。

## 2．先看图和候选消息的报告

JOSM 选择“文件→打开”，打开 `examples/main_pauline_v13/input/source_lanelet2.osm`，无需底图也可显示。示例还包含同批兼容输入、坐标配置、策略、MAP 候选和重建结果。[文件说明](examples/main_pauline_v13/README.zh-CN.md)。

仅检查 JSON，只需 map-tools 子模块和 Python 标准库：

```bash
python3 tools/hdmap_workflow.py audit --output-dir work/candidate_review_01
```

浏览器打开 `work/candidate_review_01/audit.html`，同目录保留机器 JSON 和日志。候选记录是 **0 ERROR、13 WARNING、9 INFO**，不是零警告验收。检查其他兼容 MAP JSON，加 `--input /实际绝对路径/map.json`。

输出目录必须全新，已有 `_01` 时改用 `_02`。不覆盖输入、expected 或旧报告；检查器不自动填值、不改地图。加 `--strict` 时警告也阻断。

## 3．运行 Lanelet2→MAP→解码→Lanelet2

使用全新 Ubuntu／WSL Python 3.10 隔离环境，与 QGIS／CommonRoad 分开：

```bash
python3 -m venv .venv-converter
source .venv-converter/bin/activate
python -m pip install -c requirements-converter.txt ./modules/codec ./modules/map-tools
python tools/hdmap_workflow.py run-example --output-dir work/v13_run_01
```

此命令依次执行正向转换、UPER 编解码、重建、用**未合并边界版**再次转换、字段检查，并单独核对已有动作候选的字节。不会静默修补缺项。

| `work/v13_run_01/` 下的输出 | 查看方式 |
|---|---|
| `forward/generated_map.json`、`decoded_map.json` | VS Code 展开字段和节点 |
| `forward/generated_map.MAP` | 扩展名为 `.MAP` 的 HEX 文本，保存实际报文字节 |
| `reverse/reconstructed_lanelet2.osm` | JOSM 查看边界整理前结果；此版本参与固定点检查 |
| `reverse/reconstructed_lanelet2_shared.osm` | 单独公共边界整理版；整理可能移动几何 |
| `fresh_audit/audit.html`、`candidate_audit/audit.html` | 浏览器分别查看新生成结果与已有候选 |
| `candidate_codec/result.json` | 候选字典／字节核对，包括保存的 807 字节载荷 |
| `run_summary.json`、各 `.log` | 汇总结果和诊断 |

**本例预期返回 1。** 数值转换和字节检查通过，但新生成 MAP 按所选 profile 仍缺四条出口车道的车道级动作，报告 **4 ERROR、13 WARNING、9 INFO**。之前人工补齐的候选包含这些约定值，报告 **0 ERROR、13 WARNING、9 INFO**。不能用“编解码通过”替代字段验收。返回 2 是环境或输入输出问题，应看报错与日志。[详细解释](docs/workflow/VALIDATION.md)。

也可以直接调用模块：

```bash
python -m lanelet2_map.pipeline --osm examples/main_pauline_v13/input/converter_input.osm --config examples/main_pauline_v13/input/configs.json --policy examples/main_pauline_v13/input/map_generation_policy.json --output-dir work/custom_forward_01
```

其他路口必须提供对应 OSM、含 `origin.lat`／`origin.lon` 的配置及已审阅策略。不能把本例测试编号、未知信号组照抄为实际部署配置。

## 4．从卫星处理和人工绘制开始

**本仓库不附安装包、卫星 TIFF、DEM 或私有依赖源码副本。** 用官方 QGIS／JOSM 安装来源，按许可取得影像与地形／转换网格，参见[影像交接](docs/workflow/IMAGERY.md)：包括输入、既有入口、成功标志和此次复现范围。

之后复用 HDMapCreater 既有流程：[下载 OSM](docs/download_osm_map.md)→[编辑拓扑](docs/edit_topology.md)→[几何微调](docs/fine_tune.md)→[验证输出](docs/verification.md)。这是人工绘制／审阅，不是从照片自动提取全部车道。交接时保留底图版本、OSM、坐标配置、策略及未确认事项。随仓库提供最后 V13，不要求靠截图重放全部人工编辑。

## 5．检查、测试及交付范围

检查包括必需结构、类型／范围、已提供可选结构的必填子字段、引用、项目依赖信息和可选功能。`signalGroup: 0` 表示未知，应复核；`delta.x: 0` 可以是有效零位移。实际等级由固定代码与 `shared-review` 决定，不由 PPT 颜色直接决定。ERROR 阻断，WARNING 在 `--strict` 下阻断，INFO 不阻断。[现行规则](modules/map-tools/docs/map-field-audit.md)。

```bash
python3 -m unittest discover -s tests -v
```

公开 CI 仅运行这些交付测试和示例哈希，不冒充私有编解码或许可影像验证。转换链在新 WSL 环境另行实际运行，见[验证记录](docs/workflow/VALIDATION.md)。

保留已知限制：测试 ID `1`、未确认信号组、缺少实测高程和已核实限速、未绘制骑行连接，以及历史共享停止节点失败。公共边界整理和字节固定点承诺分开；VSIM／SRMAuth 和真实控制器映射未验收。

## 版本管理与回退

本次在 `feature/hdmap-workflow-integration`，保留 `master` 制图实现。[原 README](docs/UPSTREAM_README.md)、[固定版本](workflow/modules.lock.json)、[V13 哈希](examples/main_pauline_v13/files.sha256.json) 和[来源说明](docs/workflow/ATTRIBUTION.md) 保留追溯。需要原流程时，先保留未提交工作，再将干净 checkout 切到 `master`；复现指定整合版本时，检出对应提交并运行 `git submodule update --init`。
