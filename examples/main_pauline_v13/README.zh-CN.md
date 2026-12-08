# Main–Pauline V13 示例

**简体中文** | [English](README.md)

这是最后人工审阅的 Main–Pauline V13，用作 HD Map 总流程中的实际地图输入与验证案例。Main–Stadium 是 PPT 中另一个历史示例，两者不混用。原图及所有原目录保持不变。

## 文件选择

| 文件 | 用途 |
|---|---|
| `input/source_lanelet2.osm` | 用户最后绘制的原始 V13；在 JOSM 中打开 |
| `input/converter_input.osm` | 同批历史转换使用的兼容输入；12 个内部 lanelet 的 subtype 作规范化，所有节点坐标与原图相同 |
| `input/configs.json` | 对应坐标原点及二维策略 |
| `input/map_generation_policy.json` | 同批实际运行的路口策略，包含本地测试编号、车道编号和已有连接 |
| `reference/historical_forward/` | 旧转换器生成的 MAP JSON、HEX 和检查记录；尚未补齐 11 条车道级动作 |
| `expected/maneuvers_candidate/` | 后续补齐 11 条机动车车道级动作的 JSON、HEX、原生解码 JSON 和历史验证记录 |
| `expected/reconstruction/` | 从动作候选 MAP 重建的 Lanelet2，以及公共边界整理版和历史检查记录 |
| `provenance/` | 来源路径与 SHA-256、此次文件核对，以及当前审查脚本的 JSON／HTML 报告 |

先看原图，使用 `input/source_lanelet2.osm`。验证最终消息候选，使用 `expected/maneuvers_candidate/map.json`。JOSM 查看重建结果，使用 `expected/reconstruction/reconstructed_lanelet2_shared.osm`。

## 在转换工具仓库中运行

本示例已纳入 HDMapCreater 整合分支。统一命令见根目录 README；下列直接模块命令适用于把本目录复制到独立转换仓库的 `examples/main_pauline_v13/` 后运行。使用 Python 3.10+，每次更换输出目录名；不要覆盖本示例的 `input`、`reference` 或 `expected`。

仅检查 JSON 不需要安装 Lanelet2 或编解码器：

```bash
python -X utf8 scripts/check_map_fields.py --profile shared-review --output work/main_pauline_v13_review_01/audit.json examples/main_pauline_v13/expected/maneuvers_candidate/map.json
python -X utf8 scripts/render_map_audit.py work/main_pauline_v13_review_01/audit.json --output work/main_pauline_v13_review_01/audit.html
```

进行正反向转换，需要按工具仓库安装指南准备 Linux／WSL、Lanelet2 和匹配的编解码依赖：

```bash
python -m lanelet2_map.pipeline --osm examples/main_pauline_v13/input/converter_input.osm --config examples/main_pauline_v13/input/configs.json --policy examples/main_pauline_v13/input/map_generation_policy.json --output-dir work/main_pauline_v13_forward_01
python -m lanelet2_map.reverse --map-json work/main_pauline_v13_forward_01/decoded_map.json --policy work/main_pauline_v13_forward_01/map_generation_policy.json --original-osm examples/main_pauline_v13/input/converter_input.osm --boundary-merge-tolerance-m 0.5 --output-dir work/main_pauline_v13_reverse_01
```

0.5 m 是历史公共边界整理采用的项目策略，不是 SAE 的硬性限值。历史转换版本为 `89a5d50e70f88745400d1fb12068ad45d0848a54`；当前独立转换器已有后续更改，以上命令是当前接口的运行入口，不保证与历史 HEX 字节完全相同。

后续补齐 11 条车道级动作是单独的 MAP 数据修改，不是修改 OSM。重新转换原图不会自动等同于这个候选版。此次核对确认候选 JSON 相对历史生成 JSON 仅新增这 11 处 `maneuvers`；候选 HEX 为 807 字节。结构、几何、字段和字节一致性需分别判断。

## 当前结果与尚未确认的信息

2026-12-07 使用本机 `lanelet2-map-tools` 的 `docs/hdmap-workflow-handoff` 分支 `7b147d7`，对动作候选运行 `shared-review`：**0 ERROR、13 WARNING、9 INFO**。报告保留在 `provenance/candidate_audit_20261207.*`。这不是零警告验收。

- MAP 有 19 条路径：11 条机动车道、5 条自行车道、3 条人行横道，以及 12 条连接。
- 路口 ID `1` 为本地测试编号，未核实正式编号。信号组中有 9 个零值及 3 处未提供，真实控制映射待确认；不猜组号。
- 四条出口车道的直行允许动作依据当时同意的项目约定，不代表独立现场核实。
- 自行车路段保留；未绘制的路口骑行连接不补造。停车场连接只沿用已绘制内容，不补造内部道路。
- 历史闭环总记录 `all_checks_passed=false`，未通过项为 `shared_stop_nodes`。历史的字节固定点通过不能替代这一项，也不能隐去此限制。
- 此次完成文件身份、坐标一致性、候选差异、引用及 JSON 字段审查；没有重新运行完整 Lanelet2／HEX 闭环，也未运行 VSIM／SRMAuth。

## 卫星底图和安装包

本示例不包含卫星影像、DEM、软件安装包或私有依赖源码。原始卫星数据须按其许可另行获取；影像处理参见 `satellite_lanelet2` 的中英文说明。无需卫星底图即可运行本示例的 MAP 转换与字段检查，JOSM 也可以直接打开 OSM。需带底图查看时，按影像模块说明加载用户自己的 GeoTIFF／本地瓦片服务。

根目录固定模块版本并记录新隔离环境运行。本例仍有现场信息待核实，详见根目录验证说明。
