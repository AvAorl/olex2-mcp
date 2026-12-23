# Olex2 MCP Server

[English](README.md) · 简体中文

[安装](docs/installation.md) · [客户端配置](docs/configuration.md) · [使用示例](examples/README.md) · [故障排查](docs/troubleshooting.md)

[![Windows tests](https://github.com/AvAorl/olex2-mcp/actions/workflows/tests.yml/badge.svg)](https://github.com/AvAorl/olex2-mcp/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-blue)](pyproject.toml)
[![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

通过本地 MCP 客户端读取已保存的单晶模型、比较 SHELXL 精修结果，并在 Olex2 独立副本中绘图。本项目是独立第三方 Windows 预览版，与 Olex2 和 SHELX 官方均无隶属关系。

## 功能与演示

试问 **“测量 sample 项目 model.res 中 C1 最近的原子接触，并查看 Q1，不运行精修。”** [自动测试](tests/test_server.py)生成边长 10 Å 的立方晶胞，得到 C1–O1 距离 **1.40 Å**，Q1 峰值 **0.42**。合成数值仅用于展示接口。

- 查看对称邻居、占位、位移参数和差值电子密度峰。
- 比较精修指标与文本，递归备份并恢复到新分支。
- 预览支持的修改，获批后在副本运行 SHELXT 或 SHELXL，导出 PNG。

## 系统要求与快速安装

使用 Windows、PowerShell 和外部 Python 3.12 x64。Windows 自动测试覆盖 Python 3.12 和 3.13 的文件工具。本地 Olex2 联调使用 3.12。文件分析可独立运行。绘图需要 Olex2 1.5 及其内置 Python，计算另需具备使用许可的 SHELX 程序。

在新下载的项目目录中运行以下命令。需要图形控制时，先启动并关闭一次 Olex2，在安装命令末尾加 `-Bridge`。安装器会保护已有用户脚本。

```powershell
.\scripts\install.ps1
.\.venv\Scripts\python.exe -X utf8 -m olex2_mcp.project
```

输入代号 `sample`，回车选择只读，填写独立项目目录的绝对路径，输入 YES。**首次访问可能复制整个文件夹及所有子目录。** 卸载时先关闭客户端和 Olex2，移除客户端条目，运行 `.\scripts\uninstall.ps1`。详见[安装与卸载](docs/installation.md)。

### 客户端配置

将 [Codex TOML](examples/codex.toml) 或 [Claude Desktop / Cursor JSON](examples/mcp_config.example.json) 合并到客户端配置，替换为安装时输出的解释器路径。重启后调用 `get_olex2_status`。参阅 [Claude Code、环境变量和客户端验证范围](docs/configuration.md)。

## 架构与通信

```mermaid
flowchart LR
    C[MCP client] <-->|stdio| S[External Python server]
    S -->|read| F[Registered project]
    S -->|snapshot| H[Private history]
    S -->|prepare copies| W[Work branches]
    S -->|fixed program| R[SHELXT or SHELXL]
    R -->|results| W
    S <-->|JSON files| Q[Local IPC]
    Q <-->|poll and reply| B[Embedded Python bridge]
    B -->|display actions| O[Olex2 viewer]
    O -->|PNG| Q
```

## 工具列表

示例使用虚构文件名，ID 须替换为本地真实值。问号表示可选。

| 工具 | 功能 | 参数 | 调用示例 |
|---|---|---|---|
| `get_olex2_status` | 检查连接与授权 | — | `{}` |
| `get_current_structure` | 读取当前已保存模型 | — | `{}` |
| `list_project` | 文件分组与最新 LST | project | `{"project":"sample"}` |
| `read_file` | 分段读取文本 | project, name, offset?, limit? | `{"project":"sample","name":"model.res"}` |
| `get_structure` | 解析 RES、INS 或 CIF | project, name | `{"project":"sample","name":"model.res"}` |
| `get_bond_lengths` | 计算接触距离与夹角 | project, name, label, cutoff? | `{"project":"sample","name":"model.res","label":"C1"}` |
| `get_q_peaks` | 查询差峰和邻近原子 | project, name | `{"project":"sample","name":"model.res"}` |
| `check_absences` | 筛查 HKLF 4 系统消光 | project, name | `{"project":"sample","name":"model.res"}` |
| `get_refinement_statistics` | 提取精修指标 | project, name | `{"project":"sample","name":"model.lst"}` |
| `analyze_structure` | 标记待复核问题 | project, name | `{"project":"sample","name":"model.res"}` |
| `compare_refinements` | 比较文件与指标 | project, name, other_project, other_name | `{"project":"sample","name":"model.res","other_project":"sample","other_name":"prior.res"}` |
| `backup_structure` | 递归备份整个目录 | project | `{"project":"sample"}` |
| `restore_structure` | 恢复到新分支 | project, version | `{"project":"sample","version":"0123456789abcdef"}` |
| `propose_run` | 预览计算方案 | project, name, program, reason, changes? | `{"project":"sample","name":"model.res","program":"shelxl","reason":"Review baseline refinement"}` |
| `run_shelxl` | 在副本中精修 | project, name, approval? | `{"project":"sample","name":"model.res","approval":"0123456789abcdef"}` |
| `run_shelxt` | 在副本中求解 | project, name, approval | `{"project":"sample","name":"model.res","approval":"0123456789abcdef"}` |
| `export_cif` | 复制已有 CIF | project, name | `{"project":"sample","name":"model.cif"}` |
| `open_structure` | 打开查看副本 | project, name | `{"project":"sample","name":"model.res"}` |
| `execute_olex2_command` | 执行受限显示操作 | action | `{"action":"q_off"}` |
| `atom_colour` | 修改原子球颜色 | element, colour | `{"element":"O","colour":"0088FF"}` |
| `export_structure_image` | 本地保存 PNG | high_resolution? | `{}` |
| `capture_structure_image` | 将视口图像发送给客户端 | — | `{}` |

## 使用示例

- “读取当前已保存模型，列出占位或位移参数异常的氧位点，区分观察结果和无序假设。”
- “比较 sample 项目 prior.res 和 model.res，解释 R1 前先核对最新 LST 时间。”
- “在查看副本打开 model.res，隐藏 Q 峰并保存本地 PNG，不把图片发送给模型。”

## 常见问题与排查

**为什么显示离线？** 文件分析可独立工作。检查用户钩子并仅保留一个授权窗口。**能直接覆盖原件吗？** 计算和恢复均新建分支，请人工复核后再采用。见[故障排查](docs/troubleshooting.md)。

## 安全与已知限制

仅使用可信本地文件。只读模式仍允许备份、创建副本及显示操作，客户端可能将结果发给远端模型。登记前请阅读[安全说明](SECURITY.md)。只有明确启用 auto 的项目才允许免审批按原模型运行 SHELXL。分析依赖已保存文件，只解析部分 SHELX 语法，含针对 Eu 的经验规则和中文诊断。计算限普通 HKLF 4。所有结论须独立复核。

## 贡献、许可与致谢

参阅[贡献指南](CONTRIBUTING.md)、[版本说明](CHANGELOG.md)和 [MIT 许可](LICENSE)。感谢 Olex2、SHELX、MCP Python SDK、NumPy 和 Gemmi 维护者。[第三方许可](docs/licenses.md)单独适用。
