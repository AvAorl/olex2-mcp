# Install on Windows

1. Install 64-bit Python 3.12 with venv and pip. Use PowerShell in a short, writable checkout. The package also permits 3.13, which is unverified. Keep the checkout in place.
2. For file analysis run `.\scripts\install.ps1`. If necessary supply `-Python 'D:\Python312\python.exe'`. This creates a dedicated .venv and installs build tools and runtime packages from your pip index. An existing .venv is protected.
3. For GUI control, start Olex2 1.5 once then save and close it. On a fresh checkout use `.\scripts\install.ps1 -Bridge` instead. The script looks under `%APPDATA%\Olex2Data\*\site-packages`. Select a profile explicitly with `-Site 'D:\Profile\site-packages'`. A new user customScripts.py imports the default example module and runs the installed bridge using embedded Python. It can shadow vendor customizations. Review your vendor module first. Existing user hooks are never overwritten. If the server is installed already, use `.venv\Scripts\python.exe scripts\hook.py install` with an optional profile directory as the last argument. Restart Olex2.
4. Run `.venv\Scripts\python.exe -X utf8 -m olex2_mcp.project`. Enter an ASCII alias, press Enter for read mode, supply an absolute local directory containing RES, INS or CIF, then type YES. The first read backs up the entire tree. Mode remove unregisters the original. Mode auto allows unchanged SHELXL runs without approval.
5. [Connect a client](configuration.md). Ask for get_olex2_status before working. For display actions start with one empty bridged window and open_structure. Save manual edits before switching copies.
6. For assisted runs, inspect the plan and both inputs locally. Within 30 minutes run `.venv\Scripts\python.exe -X utf8 -m olex2_mcp.approve PLAN_ID` and type YES only if correct. Supply this ID as approval with the same program, project and filename. Each approval is consumed once. Review the new work folder before adopting results.

## Remove

Close clients and Olex2, remove the client entry and run `.\scripts\uninstall.ps1`. It removes the marked .venv, including anything you added there, and its unchanged managed hook. If a hook was edited, review it manually. Private state is retained. Archive needed results before separately removing state. No vendor software is removed.

## Integration checklist

Use a disposable profile and a trusted sample. Check heartbeat, read the saved model, open a copy, hide Q peaks, export a PNG and inspect its dimensions. Compare the input HKL checksum before and after a licensed test calculation. Check that an invalid approval is refused. Keep all generated files outside Git. See [contributing](../CONTRIBUTING.md) for offline tests.
