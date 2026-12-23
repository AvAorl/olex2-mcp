# Example prompts

Replace sample and model.res with an authorized alias and saved filename. Configure [Codex](codex.toml) or a [JSON client](mcp_config.example.json) first.

### Check the connection
> Check Olex2 status. List authorized aliases without reading any project files.

### Review a model
> In sample, read model.res and the matching LST. Report R1, wR2, GooF and the highest residual peak. Flag missing or older results. Do not run calculations.

### Inspect an oxygen site
> For O1 in sample/model.res, list contacts within 3.2 Å with symmetry operations. Separate possible disorder from confirmed observations.

### Export a view
> Open sample/model.res in a viewer copy. Hide Q peaks, save a high-resolution PNG and return only its dimensions and local path.
