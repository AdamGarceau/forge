## Maintainer note

Forge 2.0 is an agent. `agents/forge.md` is the product, and `agents/forge-games.md` (with a Codex copy, `forge-games.toml`) is the games specialist. `SKILL.md` only points to them, and `references/` holds the short guides they read when needed. Standalone scripts that need no state file are in `scripts/`. Keep the agent file short enough to read in one sitting. Put detail in a guide.

The maintainer keeps a separate live copy with machine-specific paths. Anything portable that changes in one copy goes into the other in the same session. No names, paths, client details or keys in this repo. Don't copy a local file here without reading all of it.

`legacy/` is Forge 1.x. Fix it only if it breaks for someone finishing an old project. Its tests run from `legacy/scripts`. Code that only makes sense with the old driver goes there. A script that works on its own from a plain folder goes in `scripts/`, with a command line and a test.

## Checks before a release

```bash
(cd scripts && for t in test_*.py; do python3 "$t" || exit 1; done)
(cd legacy/scripts && for t in test_*.py; do python3 "$t" || exit 1; done)
python3 -c "import tomllib; tomllib.load(open('agents/forge-games.toml','rb'))"
bash -n install.sh
```

Update `VERSION`, the badge in `README.md`, and `CHANGELOG.md` together.
