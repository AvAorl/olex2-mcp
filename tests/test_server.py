"""Synthetic P1 geometry and stdio integration. No external programs required."""

import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MODEL = """TITL Synthetic
CELL 0.71073 10 10 10 90 90 90
ZERR 1 0.01 0.01 0.01 0 0 0
LATT -1
SFAC C O
UNIT 1 1
FVAR 1
C1 1 0.10 0.20 0.30 11.0 0.03
O1 2 0.24 0.20 0.30 11.0 0.03
HKLF 4
END
Q1 1 0.30 0.20 0.30 11.0 0.05 0.42
"""


def fixture(p):
    p.mkdir()
    (p / "model.res").write_text(MODEL)
    (p / "model.lst").write_text(
        "R1 = 0.045 for 100 Fo > 4sig(Fo) and 0.060 for all 120 data"
    )
    (p / "model.hkl").write_text(
        "   1   0   0   50.00    2.00\n   0   0   0    0.00    0.00\n"
    )
    (p / "model.cif").write_text("data_demo\n_cell_length_a 10\n")
    (p / "unsafe.ins").write_text("+outside.ins\n" + MODEL)


class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_protocol(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            p = base / "晶体 one"
            fixture(p)
            home = base / "状态"
            home.mkdir()
            (home / "settings.json").write_text(
                json.dumps(dict(projects={"sample": str(p)}, automatic=[]))
            )
            params = StdioServerParameters(
                command=sys.executable,
                args=["-X", "utf8", "-m", "olex2_mcp.server"],
                env={"OLEX2_MCP_HOME": str(home)},
            )
            async with stdio_client(params) as streams, ClientSession(*streams) as c:
                await c.initialize()
                tools = await c.list_tools()
                self.assertEqual(len(tools.tools), 22)
                names = {tool.name for tool in tools.tools}
                for filename in ("README.md", "README_CN.md"):
                    page = Path(__file__).resolve().parents[1] / filename
                    rows = page.read_text("utf8").splitlines()
                    documented = [
                        row.split("`")[1] for row in rows if row.startswith("| `")
                    ]
                    self.assertCountEqual(documented, names, filename)

                async def call(tool, args, deny=False):
                    r = await c.call_tool(tool, args)
                    self.assertEqual(r.isError, deny, (tool, r.content))
                    if not deny and r.content:
                        return r.content[0].text

                project = dict(project="sample")
                args = dict(**project, name="model.res")
                self.assertFalse(
                    json.loads(await call("get_olex2_status", {}))["connected"]
                )
                self.assertIn("model.lst", await call("list_project", project))
                self.assertIn("Synthetic", await call("read_file", args))
                self.assertEqual(
                    len(json.loads(await call("get_structure", args))["atoms"]), 3
                )
                self.assertEqual(
                    json.loads(
                        await call("get_bond_lengths", dict(**args, label="C1"))
                    )["neighbors"][0]["distance"],
                    1.4,
                )
                self.assertIn("0.42", await call("get_q_peaks", args))
                self.assertIn(
                    "0.045",
                    await call(
                        "get_refinement_statistics", dict(**project, name="model.lst")
                    ),
                )
                await call("check_absences", args)
                await call("analyze_structure", args)
                await call(
                    "compare_refinements",
                    dict(**args, other_project="sample", other_name="model.res"),
                )
                v = await call("backup_structure", project)
                branch = await call("restore_structure", dict(**project, version=v))
                self.assertEqual(
                    (home / "work" / branch / "model.res").read_text(), MODEL
                )
                await call("export_cif", dict(**project, name="model.cif"))
                await call(
                    "propose_run",
                    dict(**args, program="shelxl", reason="Inspect synthetic model"),
                )
                for name in [
                    "../model.res",
                    "model.res:stream",
                    "NUL",
                    "model.res.",
                    "bad.exe",
                ]:
                    await call("read_file", dict(**project, name=name), True)
                await call(
                    "propose_run",
                    dict(
                        **project, name="unsafe.ins", program="shelxl", reason="blocked"
                    ),
                    True,
                )
                await call("execute_olex2_command", dict(action="invalid"), True)
                await call("run_shelxl", args, True)
                await call("run_shelxt", dict(**args, approval="invalid"), True)
                self.assertEqual((p / "model.res").read_text(), MODEL)

    def test_examples(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        js = json.loads((examples / "mcp_config.example.json").read_text())[
            "mcpServers"
        ]["olex2"]
        toml = tomllib.loads((examples / "codex.toml").read_text())["mcp_servers"][
            "olex2"
        ]
        self.assertEqual(js, toml)


if __name__ == "__main__":
    unittest.main()
