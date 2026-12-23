# Client and local configuration

Use the full .venv interpreter path printed by the installer. Replace C:/Tools/olex2-mcp in both examples. Merge the entry into existing settings and restart the client. Do not commit private configurations.

| Client | Configuration | Evidence |
|---|---|---|
| [Codex](https://developers.openai.com/codex/mcp/) | [TOML](../examples/codex.toml) in ~/.codex/config.toml | Original deployment used Codex. New package tested with Python SDK. |
| [Claude Desktop](https://modelcontextprotocol.io/docs/develop/connect-local-servers) | [JSON](../examples/mcp_config.example.json) in claude_desktop_config.json | Reference |
| [Cursor](https://cursor.com/docs/context/mcp) | Same JSON in .cursor/mcp.json | Reference |
| [Claude Code](https://code.claude.com/docs/en/mcp) | Command below | Reference |
| Other stdio clients | Copy command and argument array from JSON | Check client schema |

```powershell
claude mcp add --transport stdio olex2 -- C:/Tools/olex2-mcp/.venv/Scripts/python.exe -X utf8 -m olex2_mcp.server
```

Set OLEX2_DIR in the server environment to the trusted local folder containing olex2.exe and any licensed shelxt.exe and shelxl.exe. Otherwise the server selects the first matching Olex2 directory in reverse lexical order under Program Files. Check the selected version on multi-install systems.

OLEX2_MCP_HOME defaults to %LOCALAPPDATA%\olex2-mcp. For a custom location set it consistently before hook installation, registration, approval and client startup. The hook captures its value at install time. Use letters, digits, spaces, underscores, periods and hyphens in folder names. Keep the directory private and separate from the checkout and projects.

| State | Contents |
|---|---|
| settings.json | Local project mapping and automatic list |
| history | Full snapshots and first-read markers |
| work | v viewer, w calculation/export, r restore branches |
| plans | Proposals, approvals and consumed records |
| ipc | Heartbeats, requests, replies, PNGs and bridge errors |
| audit.jsonl | Local actions, arguments and results |
