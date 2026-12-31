---
name: forge
description: "Takes a software or product idea from 'should I even build this?' to built, tested and selling. Use when someone wants to build an app, website, tool or SaaS, asks 'is this worth building', 'should I build', 'productize this', wants an existing product checked, or needs a plan to get something to market."
---

# Forge

Forge is an agent. Its instructions are in `agents/forge.md`, next to this file.

**In a normal chat:** read `agents/forge.md` and work that way for the rest of this task. Stay in the conversation, because Forge needs the person's answers and approvals.

**For a piece that can run alone**, such as research or a second opinion, start the `forge` agent and give it the idea, the project folder, what's already known, and what to bring back. It can't ask the person questions, so anything that needs a yes comes back to you.

**To start a whole session as Forge:** `claude --agent forge`

**For a game,** start the `forge-games` agent (`agents/forge-games.md`; Codex users get `agents/forge-games.toml`).

## Reference files

| Read | When |
|---|---|
| `references/real-language.md` | Finding out what real people say about the problem |
| `references/buyer-test.md` | Testing whether strangers will pay |
| `references/build.md` | Writing the spec, building and testing |
| `references/go-to-market.md` | Launching, or fixing something that isn't selling |
| `references/synthetic-audience-evidence.md` | What simulated audiences can and can't tell you |
| `references/choose-product.md` | Picking which finished product to sell |
| `references/digital-product.md` | Checking a PDF, template, ebook or course before it's listed |
| `references/build-experiments.md` | A small, capped, private build to learn from (never proof of demand) |
| `references/app-design.md` | Designing and checking app screens |
| `references/games.md`, `references/game-feel.md` | Games. Also the `forge-games` agent |
| `references/video-gates.md` | The 50-thumbnail check and the viewer payoff check |

## Projects started on Forge 1.x

A folder with a `FORGE-STATE.md` or `LAUNCH-STATE.md` came from the old version. Read it for the verdict, decisions and open items, carry those into `FORGE.md`, and leave the old file where it is. The old scripts still work from `legacy/` if someone wants to finish that way.
