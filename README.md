# Olex2 MCP Server

English · [简体中文](README_CN.md)

[Install](docs/installation.md) · [Configure](docs/configuration.md) · [Example prompts](examples/README.md) · [Troubleshooting](docs/troubleshooting.md)

[![Windows tests](https://github.com/AvAorl/olex2-mcp/actions/workflows/tests.yml/badge.svg)](https://github.com/AvAorl/olex2-mcp/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.12%20%7C%203.13-blue)](pyproject.toml)
[![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Inspect a saved single-crystal model, compare SHELXL refinements and render isolated copies in Olex2 from a local MCP client. This independent Windows preview has no official affiliation with Olex2 or SHELX.

## Features and demo

Ask **“In sample/model.res, measure the nearest contact to C1 and inspect Q1. Do not run refinement.”** The generated [test fixture](tests/test_server.py) has a 10 Å cubic cell. The server reports C1–O1 at **1.40 Å** and Q1 with peak value **0.42**. These synthetic values demonstrate the interface only.

- Inspect symmetry neighbors, site occupancies, displacement parameters and difference peaks.
- Compare statistics and model text. Back up a folder and restore it to a new branch.
- Preview supported edits, run approved SHELXT or SHELXL jobs on copies and export PNGs.

## Requirements and quick start

Use Windows, PowerShell and external Python 3.12 x64. Windows CI tests file tools on Python 3.12 and 3.13. Local Olex2 integration was tested with 3.12. File analysis works without the GUI. For visualization use Olex2 1.5 with its own embedded Python. Calculations require separately licensed SHELX programs.

From a fresh checkout run the following commands. For GUI support first launch and close Olex2, then add `-Bridge` to the install command. Existing user scripts are protected.

```powershell
.\scripts\install.ps1
.\.venv\Scripts\python.exe -X utf8 -m olex2_mcp.project
```

Enter alias `sample`, press Enter for read mode, enter a dedicated absolute project directory, then type YES. **First access can copy the entire folder including subfolders.** See [installation and removal](docs/installation.md).

### Client configuration

Merge [Codex TOML](examples/codex.toml) or [Claude Desktop / Cursor JSON](examples/mcp_config.example.json) into your client. Replace the interpreter path with the one printed during installation. Restart and ask for `get_olex2_status`. See [Claude Code, environment variables and client test coverage](docs/configuration.md).

## Architecture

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

## Available tools

Examples use synthetic names. Replace IDs with real local values. Optional arguments carry a question mark.

| Tool | Purpose | Parameters | Example arguments |
|---|---|---|---|
| `get_olex2_status` | Check bridge and permissions | — | `{}` |
| `get_current_structure` | Read saved active model | — | `{}` |
| `list_project` | Group files and locate latest LST | project | `{"project":"sample"}` |
| `read_file` | Read text by character range | project, name, offset?, limit? | `{"project":"sample","name":"model.res"}` |
| `get_structure` | Parse RES, INS or CIF | project, name | `{"project":"sample","name":"model.res"}` |
| `get_bond_lengths` | Measure contacts and angles | project, name, label, cutoff? | `{"project":"sample","name":"model.res","label":"C1"}` |
| `get_q_peaks` | Locate peaks and neighbors | project, name | `{"project":"sample","name":"model.res"}` |
| `check_absences` | Screen HKLF 4 absences | project, name | `{"project":"sample","name":"model.res"}` |
| `get_refinement_statistics` | Extract refinement metrics | project, name | `{"project":"sample","name":"model.lst"}` |
| `analyze_structure` | Flag model issues | project, name | `{"project":"sample","name":"model.res"}` |
| `compare_refinements` | Diff files and metrics | project, name, other_project, other_name | `{"project":"sample","name":"model.res","other_project":"sample","other_name":"prior.res"}` |
| `backup_structure` | Snapshot entire folder | project | `{"project":"sample"}` |
| `restore_structure` | Restore into a new branch | project, version | `{"project":"sample","version":"0123456789abcdef"}` |
| `propose_run` | Preview an assisted run | project, name, program, reason, changes? | `{"project":"sample","name":"model.res","program":"shelxl","reason":"Review baseline refinement"}` |
| `run_shelxl` | Refine a copy | project, name, approval? | `{"project":"sample","name":"model.res","approval":"0123456789abcdef"}` |
| `run_shelxt` | Solve on a copy | project, name, approval | `{"project":"sample","name":"model.res","approval":"0123456789abcdef"}` |
| `export_cif` | Copy an existing CIF | project, name | `{"project":"sample","name":"model.cif"}` |
| `open_structure` | Open a viewer copy | project, name | `{"project":"sample","name":"model.res"}` |
| `execute_olex2_command` | Change display using fixed actions | action | `{"action":"q_off"}` |
| `atom_colour` | Change sphere RGB | element, colour | `{"element":"O","colour":"0088FF"}` |
| `export_structure_image` | Save local PNG | high_resolution? | `{}` |
| `capture_structure_image` | Send viewport to client | — | `{}` |

## Usage examples

- “Read the saved active model and list oxygen sites with unusual occupancy or displacement parameters. Distinguish observations from hypotheses.”
- “Compare prior.res and model.res in sample. Check the latest LST timestamp before interpreting R1.”
- “Open model.res on a viewer copy, hide Q peaks and save a local PNG. Do not send the image.”

## FAQ and troubleshooting

**Why is the bridge offline?** File tools work independently. Check the user hook and leave only one authorized window. **Can I edit the original?** Calculations and restores create new branches. Review them manually. See [troubleshooting](docs/troubleshooting.md).

## Security and limitations

Only use trusted local inputs. Read mode still allows backups, copies and display actions. The client may send results to a remote model. Review [security](SECURITY.md) before registration. Automated runs are opt-in for unchanged SHELXL inputs only. Analysis uses saved files, partial SHELX parsing and heuristic checks with some Eu-specific rules and Chinese output. Plain HKLF 4 is required for runs. Verify all interpretations independently.

## Contributing, license and acknowledgements

See [contributing](CONTRIBUTING.md), [release notes](CHANGELOG.md) and [MIT](LICENSE). Thanks to the Olex2, SHELX, MCP Python SDK, NumPy and Gemmi maintainers. [Third-party terms](docs/licenses.md) apply separately.
