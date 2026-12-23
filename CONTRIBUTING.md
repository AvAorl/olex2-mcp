# Contributing

Use a clean Windows checkout with Python 3.12. Follow the [installation guide](docs/installation.md) without the GUI switch. Run `.venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v`. The suite uses generated fixtures and a separate temporary state. Format with Ruff and keep bridge syntax compatible with embedded Python 3.8.

Submit small changes with a synthetic reproducer, expected units and provenance, tests, and both README updates. Describe Windows, Python and Olex2 versions for integration reports. Never attach real diffraction files, console transcripts or GUI screenshots. See [security](SECURITY.md).

Before a release, check a fresh installation and removal, run CI and manual bridge tests, audit the staged tree and commit metadata, and update the changelog. Tag a reviewed commit only after publication approval.

## Changing an MCP tool

1. Preserve existing argument names and defaults where possible.
2. Update the English and Chinese tool tables with valid JSON examples.
3. Exercise both an allowed call and an invalid request using synthetic files.
4. Check that file access, backup scope and approval requirements match the tool description.
