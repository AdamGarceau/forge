# Forge 1.x

Forge used to run as a state machine: numbered stages, gates, and a `FORGE-STATE.md` that scripts had to approve. Since 2.0 it's an agent (`agents/forge.md`). This folder keeps the old version so a project that started on 1.x can finish on it. It isn't being developed.

- `SKILL.md` and `FAMILY-RULES.md`: the old instructions
- `scripts/forge_state.py`: the old command. Run it with `python3 ~/.claude/skills/forge/legacy/scripts/forge_state.py`
- `references/`: the old gate formats

To move a project over, open it with Forge and ask it to pick up from `FORGE-STATE.md`. It keeps your verdict and decisions.

## Bounded private builds in the old driver

`scripts/forge_trial.py` and `scripts/test_bounded.py` add the private build experiment to `forge_driver.py` (two small hooks, in `stage_errors` and `cmd_run`). The strict contract is `references/bounded-build-contract.md`. The short version for the 2.0 agent is `references/build-experiments.md`. The 50-thumbnail and viewer payoff checks live in the main `scripts/` folder, because they don't need a state file.
