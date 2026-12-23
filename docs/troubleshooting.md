# Troubleshooting

- **No tools** — run `.venv\Scripts\python.exe -m pip check`, verify the full command and restart the client. A server launched manually waits on stdin.
- **Installation path error** — use a shorter checkout and a writable temporary directory. Run uninstall on the failed marked environment before retrying.
- **Offline** — check that Olex2 loaded the correct user profile and the state directories match. Inspect ipc/error.txt and the heartbeat timestamp locally. A heartbeat expires after seven seconds. Unregistered windows can be invisible. Close extra windows and modal dialogs.
- **Existing customScripts.py** — keep it intact. Use file analysis or test in a fresh Olex2 profile. Never install two competing callbacks.
- **Viewer required** — save changes, close the original structure and open a managed copy. The server reads saved files only. Check the GUI before retrying any timed-out action.
- **No refinement statistics** — verify LST timestamps and formatting. Missing fields can be null. Never infer successful convergence from the process exit code alone.
- **Run refused** — check executable location, matching HKL, plain HKLF 4, sensitive instructions, expiry and hashes. Handle complex cases manually.
- **Display path rejected** — choose a simple private state path and re-install the hook. Keep file and state paths short.
