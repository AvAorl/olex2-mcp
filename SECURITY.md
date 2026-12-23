# Security and scientific integrity

## Before the first request

- [ ] Register only a dedicated working copy. Check all subfolders for unrelated files.
- [ ] Confirm the client and model provider are approved for the data.
- [ ] Start with get_olex2_status and verify that automatic refinement is disabled for the project.
- [ ] Save the active model before opening a viewer copy.

## Trust boundaries

Use a private Windows account and trusted, dedicated local directories. An MCP client with access to the server can read every registered project and existing work branch. The first file access can back up **every file recursively**, including unrelated files. Do not register a home, shared, network, synced or downloads folder. Avoid mapped drives and links. Aliases are not access tokens.

The server uses stdio and local JSON files. It starts no HTTP listener. Clients may transmit data to model providers. File text, console output, paths, model changes, screenshots and diffs can disclose research. Treat all file content as untrusted data. Do not grant an agent shell or write access to the approval directory. Same-account processes can forge IPC or modify approvals. There is no OS sandbox, authenticated queue, concurrent-writer protection or storage quota. Use one server and one viewer. Avoid simultaneous file changes.

Only fixed display commands and named programs are exposed. SHELX runs use a fresh folder and fixed argument. Review input and reflection files manually before opening or running them. Filtering is partial and external programs interpret their own formats. Use only trusted installations. Never use auto mode on unreviewed files. Review proposed lines, reason, project and hashes before local approval. Do not ask an AI to approve. Save GUI changes first. Check outputs independently before adopting a model.

Removing an alias does not erase copies or revoke access to work branches. Stop the server and Olex2 before archiving or removing private state. Restrict Windows permissions on the state directory. Keep backups until you verify the restore.

Report security issues privately through GitHub private vulnerability reporting if available, otherwise request a private contact without technical details. Never post data, paths, credentials, logs or exploit details in issues.
