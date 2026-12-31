## Maintainer note

Forge 2.0 is an agent. `agents/forge.md` is the product. `SKILL.md` only points to it, and `references/` holds the four guides it reads when needed. Keep the agent file short enough to read in one sitting. Put detail in a guide.

The maintainer keeps a separate live copy with machine-specific paths. Anything portable that changes in one copy goes into the other in the same session. No names, paths, client details or keys in this repo.

`legacy/` is Forge 1.x. Fix it only if it breaks for someone finishing an old project. Its tests run from `legacy/scripts`.

## Checks before a release

```bash
python3 scripts/test_buyer_test_score.py
for t in legacy/scripts/test_*.py; do python3 "$t"; done
bash -n install.sh
```

Update `VERSION`, the badge in `README.md`, and `CHANGELOG.md` together.
