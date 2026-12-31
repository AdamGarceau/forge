# Changelog

All notable changes to Forge. Format follows [Keep a Changelog](https://keepachangelog.com); versioning is [SemVer](https://semver.org). Run `/forge-update` to pull the latest.

## [2.0.0] — 2026-12-31

Forge is an agent now. It used to be a state machine: numbered stages, gates, and a state file that scripts had to approve. That was a lot of machinery between a person and an answer. You now talk to one agent that decides what your idea needs next.

### Added
- **The Forge agent** (`agents/forge.md`). It works inside a normal chat, as a helper that runs alone, or as a whole session with `claude --agent forge`. It keeps plain notes in `FORGE.md`.
- **The 48-hour buyer test** (`references/buyer-test.md`, `scripts/buyer_test_score.py`). One offer, one price, three paying strangers. Based on Noah Kagan's Million Dollar Weekend test. The scorer counts orders from a local file. It never contacts anyone, takes money or approves a build.
- **Muse and Facebook groups in research** (`references/real-language.md`). Ready-to-paste questions that ask Muse which groups your buyers use and what they say, in their own words, about the problem and the fixes they've tried. Includes rules for checking quotes and respecting private groups. The same research feeds the go-to-market step.
- **Go to market** (`references/go-to-market.md`). A four-week launch plan, or a diagnosis for something that isn't selling, with a 28-day read of real sales.
- **Build guide** (`references/build.md`). A short spec, a cold second read, small slices, and a real person at the end.
- **Choosing a product** (`references/choose-product.md`). A checklist for picking one finished thing to sell: finished, rights clear, owner's yes, already for sale, earlier decisions, buyer evidence, reach.
- **Digital products** (`references/digital-product.md`). A check path for PDFs, templates, ebooks and courses: every page, link targets after redirects, the affiliate program's rules for that exact medium, marketplace rules, image rights and AI-image disclosure, screen-reader order, headings and picture descriptions, and listing claims matched to the file.
- **When research can't be finished.** If Muse, signed-in groups or ten named buyers aren't available, Forge writes a ready-to-paste prompt pack, marks the research `INCOMPLETE`, caps the verdict at "test it with buyers", and never fills the gap with synthetic scores or invented quotes.
- **Private build experiments** (`references/build-experiments.md`). A capped, private build (180 build minutes, 120 testing, 30 of the person's time, 60 upkeep, no new spending) for a 9 out of 10 idea with proven category spending. It never counts as proof of demand, and every market, security and launch step still applies. The strict 1.x checker is `legacy/scripts/forge_trial.py` with `test_bounded.py`, hooked into the old driver.
- **Forge Games** (`agents/forge-games.md`, `agents/forge-games.toml` for Codex, `references/games.md`, `references/game-feel.md`). Checks the core loop, the real toolchain and device, a playable prototype with real input, a vertical slice, and real human playtests. Tells a game from an animation posing as one. Never claims fun from automated tests.
- **50-thumbnail check** (`scripts/forge_fifty.py`). At least 50 distinct, reviewed candidates before three finalists: files, hashes, review fields, near-duplicates. Works on a plain folder.
- **Viewer payoff check** (`scripts/forge_payoff.py`). Source video, a separate control, real viewer comments, three distinct promises with proofs. Fails if the evidence changed after review. Works on a plain folder.
- **App design standard** (`references/app-design.md`). Discovery first, one main task per screen, platform-native hierarchy, access, and evidence-based task checks.
- **Tests** for the two new scripts (`scripts/test_forge_fifty.py`, `scripts/test_forge_payoff.py`), and `legacy/scripts/test_bounded.py`.
- `install.sh` also links the `forge-games` agent, and the Codex version if `~/.codex` exists.

### Changed
- Competitors charging money count as evidence of demand. They no longer count against an idea on their own.
- "Build for market" is now "test it with buyers". A simulated audience can't approve an idea by itself.
- The agent now reads the project's own notes and its owner's notes before step 1, uses one cheap reviewer for second opinions instead of a team, and checks every page of a file before calling it done.
- Script paths in the guides no longer assume you're standing in the Forge folder.

### Moved
- The state machine (`forge_state.py`, the driver, gate checks, the watchdog and their tests), the old `SKILL.md` and `FAMILY-RULES.md` are in `legacy/`. Projects started on 1.x can still finish there.

### Upgrading
- Run `/forge-update`, then `./install.sh` once so the agents get linked (`forge` and `forge-games`). From 1.12: a run no longer needs `FORGE-STATE.md`, and nothing blocks a stage for you. The checks are guidance plus standalone scripts you run on a plain folder. The bounded private build, once a driver stage, is a guide with caps (the old checker is in `legacy/`). Games, the 50-thumbnail check and the viewer payoff check now work without a state file. If you call `scripts/forge_state.py` directly, it's now `legacy/scripts/forge_state.py`.

## [1.12.0] — 2026-12-15

From the 2026-12-15 review of Forge and Forge GTM: no recorded sale from any run in the 60 days before it, gtm runs only logged and nagged, no checks for selling a Mac app, and a driver that could spend about $250 on one run.

### Added
- **The money step in gtm** (`references/gtm-money-step.md`). Stage M, after strategy and before copy: an offer, a price, a pay path (pre-order or deposit first; a waitlist needs a reason), a 28-day target and a kill rule, live only on the founder's recorded yes. Stage R, 28 days after it went live: visitors, paid orders and revenue from the checkout itself, then scale, fix or kill, and a graded `ship` outcome. Older gtm runs opt in with `forge-state migrate --money`. A hand-called pass of M or R must verify.
- **`forge-state run` drives gtm runs.** Workers get `/forge-gtm`'s stage section and the exact artifact name to write (`GTM_ARTIFACTS`); stages 0-5 pass on their artifact, M and R on their checks.
- **Gate 10, paid desktop app** (`forge_mvp.ship_errs`, `SHIP-CHECKS.md`, `scripts/mac_ship_check.sh`). BUILD FOR MARKET with a desktop delivery mode can't pass Stage 3 without signing, notarization, license keys, a clean install, a test checkout, updates, and the MCP server when SPEC.md has one. Clean install and test checkout are the founder's.

### Changed
- **Driver cost.** Haiku for Stages 0, 5 and R, sonnet elsewhere; $8 for 1, S, 2, 2H, 3 and V, $4 for the rest; fix rounds get half; the run stops (exit 4) before it could pass `FORGE_RUN_BUDGET` (default $40). Spend comes from `claude -p --output-format json` and is kept as `spend_usd`. Overrides: `FORGE_STAGE_MODELS`, `FORGE_WORKER_MODEL`, `FORGE_WORKER_BUDGET`.
- **Workers get their stage's section pasted in** instead of being sent to read the whole SKILL.md (about 62KB) or reference files this copy doesn't have.
- SKILL.md Stage 5: a market run opens its gtm run during Stage 2, and hasn't shipped until that run reaches Stage M.

## [1.11.0] — 2026-10-18

The 90% MVP. One build pass, and at first hand-off the ICP does every core job for its real job, with 0-1 small fix rounds. An audit of 35 runs measured about 60%: controls that did nothing, apps fine in the simulator and broken on the phone, features the founder took for granted, wrong domain content, the wrong delivery mode, gates forced past, and a state file that only moved when a model remembered to move it.

### Added
- **`forge-state run`, the driver** (`scripts/forge_driver.py`). The command is the step, the way GSD's execute-phase is: reconcile owed gates whose artifacts verify, run each owed stage as a fresh worker with its section of the skill, verify, record the gate, fix up to 2 rounds, then BLOCK. Stops only at a human gate with one exact ask (what, on what device, what counts as pass), recorded in `asks:`. `--dry-run`, `--until <gate>`.
- **Nine gates that check artifacts** (`scripts/forge_mvp.py`, `forge_spec.check_mvp90`; formats in `references/mvp90-gates.md`): real-target proof newer than the build; a dead-control sweep; the Stage S "what do you assume it does" round with core jobs and a domain-content line; domain truth with a sourced ledger and a 10-item spot check; delivery mode at Stage 1; an ICP one-shot walkthrough of every core job; a hand-off score (`forge-state handoff`, `human --fix|--feature`); `forge-state stalls` (read-only finish-or-kill list); judged files need a cloud or Claude judge that quotes its evidence.
- Stage 2 also needs every ROADMAP phase done.

### Changed
- A hand-called `gate <stage> pass` on a software or games run is refused unless the stage verifies, or the founder's words come with it (`--founder-said`, 3+ words).
- `waived`, `n/a` or `--force` on a blocking gate needs `--founder-said`. A human gate clears only on `human --passes`.

## [1.10.0] — 2026-10-15

Stage S: Forge writes a spec before it builds, and fresh reviewers attack the spec before any code. Until now Reggie reviewed the idea (Stage 1) and the plan-checker reviewed the GSD plan (Stage 2), but nothing reviewed what was about to be built.

Credit: the mechanics are adapted from Matt Pocock's skills (github.com/mattpocock/skills, v1.3, MIT): `grilling` (the decision-tree frontier, a recommended answer per question, facts looked up rather than asked), `domain-modeling` and `wait-what` (the glossary and the plain re-pitch), `prototype` (throwaway options for questions talk cannot settle), `to-spec` and `to-tickets` (seams, vertical slices sized to one fresh session, blocked-by links), `tdd`, `code-review` (spec and standards as two separate fresh reviewers), `pr` (merge danger: one-way or two-way door, blast radius) and `retro` (suggest, the human picks; a mechanical mistake becomes a check). Adapted, not copied.

### Added
- **Stage S, SPEC (blocking, software family, between Stage 1 and Stage 2; runs in speed-run too, compressed).** Grill the decisions in batched frontier rounds with recommended answers (Company-Builder answers its own and logs them); facts come from a helper agent, never the founder; ungrillable look-and-feel questions go to a throwaway prototype. Writes `GLOSSARY.md` (term, meaning, words to avoid), `SPEC.md` (problem, decisions with who decided, user stories, seams, out of scope, vertical slices with token estimates and blocked-by links) and `SPEC-REVIEW.md` (2 reviewers in speed-run, 3 in full and Company-Builder: completeness, Reggie on scope, a non-coder founder reader; every finding fixed or dismissed with a reason).
- **`scripts/forge_spec.py`**: the Stage S check. `forge-state gate S pass` refuses a thin spec: missing sections, an open frontier, a decision with no owner, no user story or seam, a slice over 150K tokens, a blocked-by loop or unknown slice, a word the glossary says to avoid, fewer reviewers than the mode needs, a reviewer who is the author, the same agent twice, zero findings, or a finding with no ruling or reason. `gate S n/a` is refused; skipping is a waiver with the founder's words.
- **`forge-state migrate --spec`**: runs begun before Stage S are untouched until they opt in.
- **Games family:** a light Stage S after Stage P (the prototype already proved the fun) and before the vertical slice; always 2 reviewers.
- **Stage 2 builds from the spec:** slices become the roadmap phases, tests are written first at the agreed seams, one slice per fresh session, and after every execute two fresh reviewers (spec conformance quoting the user story; code standards and smells) whose reports stay separate. The author never reviews its own work.
- **Merge danger line** on every PR, ship and deploy report: `Merge danger: one-way|two-way door, blast radius: <area>`.
- **F17 Retro (FAMILY-RULES.md, every family):** at each stage close and before clearing a long session, the agent reads itself back and suggests changes; the founder picks; a mistake a machine can spot becomes a check, not a prose rule. Recorded in the existing `LEARNINGS.md`, not a new file.
- **`validation/STAGE-S-DRYRUN-2026-10-15/`**: the proof run on Pocock's coffee-subscription "pause" toy: 3 grill rounds, a 3-option prototype, 3 fresh reviewers with 26 findings ruled, the gate passing on the reviewed spec and refusing a thin copy.

## [1.9.1] — 2026-09-30

Fixes from the first real Retro-Audit run.

### Fixed
- **Merge target when a v1 exists:** leave it, write `FORGE-REVIEW-v2.md`, and note which findings moved from READ to RAN.
- **R4 no longer reads as alarm on early repos:** each threat gets a severity and a defect vs not-built-yet column, and the report shows the defect count next to `threats_open`.
- **R3 Highs are verified by the orchestrator;** a High that rests on unchecked upstream behaviour drops to Medium.
- **R5 on a foreign repo:** `gsd-nyquist-auditor` needs a GSD phase, so quick tests are hand-written in `retro-audit-tests/` in the clone; stand-in harnesses count as RAN with their limits recorded.
- **R1 build practice:** match the toolchain the docs prescribe, build with `-j2 -k 0`, try the second compiler before calling it broken, reuse one container.
- **Where FORGE-STATE.md lives** for a review (the review directory), skip `*.env`, and foreground Agent calls in headless runs.

## [1.9.0] — 2026-09-30

Retro-Audit: Forge on a codebase it did not build. Forge's own builds get code review, a security gate, and verification from GSD in Stage 2; a repo someone else built never went through Stage 2, so a Forge review of it read the code and judged the product but never built, ran, or security-audited it.

### Added
- **Rule 15 and the `Retro-Audit mode` section in `SKILL.md`.** Product lanes (Stages 0, 1, 3, 4/5 as lenses) plus five technical lanes: R1 build + run from the README and run the test suite, R2 `/gsd-map-codebase`, R3 `gsd-code-reviewer` over the highest-risk source, R4 write a threat model then run `gsd-security-auditor` against it, R5 map README claims to tests and flag the untested ones. Every finding is tagged RAN or READ; the audit is done when each lane produced an artifact or recorded why it could not run. Read-only toward the owner: everything stays in the local clone. Track it with `forge-state init --mode retro-audit`.
- **Speed-run means `/gsd-quick --validate`.** Bare `/gsd-quick` skipped plan checking, verification, and the security gate. Speed-runs now use `--validate`, and a speed-run task that touches auth, secrets, money, network input, or root gets a `gsd-security-auditor` pass on its PLAN.md before the build counts as done.

## [1.8.0] — 2026-09-30

Sync with the maintainer's live skill: the stall monitor learns to triage, Forge asks what a build is for before it rules on it, and two months of run learnings land in the public tree.

### Added
- **Stage 0A, "ask what it's for" (blocking).** Five intake questions before any research or verdict (who it's for beyond you, any equity or revenue stake, would you mind a competitor shipping it, a second human operator, what you'd regret). Answers go in `00-idea.md` under Intended use and are the recorded basis for the run mode. A verdict change re-opens the run and expires every override granted under the old verdict. Born when a run was ruled BUILD FOR SELF and speed-run, then turned out to be a business.
- **`forge-state park "why"` / `unpark` / `focus [--off]` / `scan --park-overflow`.** A run can be parked (scan never prints it; recording any gate unparks it) or focused (pinned first in the scan). Bookkeeping never touches the `updated` idle clock.
- **The scan's WIP cap: `scan` prints at most 3 stalled runs** (focused, then FAILED, then stalest) plus one counted line; `--cap N` and `--all` override. Sixteen always-red lines trained everyone to scroll past them.
- **`forge-state watchdog [--refresh] [--json] [--no-model] [--hook-lines]`** (`scripts/forge_watchdog.py`, with `scripts/test_forge_watchdog.py`, 16 tests). Says why each stalled run stopped: `BLOCKED_ON_HUMAN`, `BLOCKED_EXTERNAL`, `DONE_UNRECORDED`, `ABANDON`, or `RESUMABLE`, from deterministic rules. An optional local model (`FORGE_LANE`) only phrases the reason and can only make a verdict more conservative. Read-only. Report and handoff paths are `FORGE_WATCHDOG_REPORT` and `FORGE_HANDOFF_DIR`.
- **`cfo` family** registered in `forge_state.py` (`forge-state init --family cfo`).
- **F4: standard external-signal sources.** Every research stage that mines real voices includes YouTube comments (Data API) and Reddit through a grounded search lane, or declares them dry with the queries tried.
- **`SKILL.md` Log**: a Stage 3 score of 9.0 collapsed on first human contact. Stage 3 decides whether a build is worth a human's ten minutes and never replaces Stage 4; ask "how many rows prove a human used this"; exercise every never-executed path; run Stage 4 on the user's own device.

### Changed
- `LEARNINGS.md` gains the run and instrument learnings from two months of real runs, genericized: verification that passes what a human fails, the deploy-root leak, the version-control precondition, the synth-survey saturation, the WIP-cap-as-silencer failure, and the watchdog's rule-order bug.
- `SKILL.md` Stage 1 expert panel falls back to running the panel inline when `sc:business-panel` is not installed (F12).
- `FAMILY-RULES.md` F7 documents the WIP cap, the idle-clock rule, and the watchdog.
- `forge_state.py`: the tracked-run scan is factored into `stalled_runs()` so the watchdog reuses the same walk; output is unchanged.

## [1.7.0] — 2026-09-11

The predictions get graded. Reggie wrote one at every stage and every gate scored every artifact; nobody scored either, so the gates stayed where they were first set.

### Added
- **`forge-state outcome <what> --predicted "…" --actual "…" --grade hit|partial|miss [--stage] [--when] [--note] [--append <file>]`** appends an entry to an `outcomes:` list in the manifest frontmatter (F15). The vocabulary is `score`, `ship`, `field`, `reggie`; any short label is accepted. `--stage` is the stage the prediction was MADE at (default: current). Empty `--predicted` or `--actual` is refused: if nothing was predicted there is nothing to grade. `--append` writes one line to a file (a panel's learnings file); `reggie` defaults to `.reggie/predictions.md` when it exists, so the ruling lands where the call was made.
- **`forge-state status`** prints the tally (`OUTCOMES: 3 hit · 1 partial · 1 miss`) and one line per entry under the human entries. A run at its last stage with none prints `OUTCOMES: none graded` in the same style as BLOCKING. Flagged, never blocked: `next` and its exit codes are unchanged. `next` on a complete run and `verdict --close` each add one reminder line when nothing was graded.
- **`forge-state scan --calibration`** tallies every graded prediction across every run by family and kind, and lists what was not a hit. This is the read that moves a gate threshold (F8). `scan --verbose` adds one line counting runs at their last stage with nothing graded; the plain scan is unchanged.

### Changed
- `FAMILY-RULES.md` F15 item 2 is the outcome step; F11 names how Reggie gets graded. `init`'s body template carries a "Graded predictions" pointer at the field.
- `SKILL.md` Stage 5 names the four outcomes for a software run.

## [1.6.0] — 2026-09-11

The persona library: panels are loaded and extended, never rebuilt per run.

### Added
- **`personas/README.md`**: the library rule (F8) and the file format one sourced panel per file, an `About this panel` section for bias warnings and retirement flags, and a required `Sources:` line on every segment. Default location `~/personas/`, `PERSONA_LIBRARY` to move it.
- **`synth_survey.py --personas <audience>`** resolves a bare name against the library (`<library>/<audience>.md`); a path still wins. One small stdlib function, `resolve_personas()`.

### Changed
- `FAMILY-RULES.md` F8 carries the load-and-extend rule and the index. `SKILL.md` Stage 1 loads from the library and extends from the CEP segments instead of building from scratch.

## [1.5.0] — 2026-09-11

The human touchpoint is a field the state machine prints, not a sentence in the prose.

### Added
- **`forge-state human "<who>" --when <date> --how "<channel>" --said "<verbatim or path>"`** appends an entry to a `human:` list in the manifest frontmatter (F5, one named real human per run; a run can have several entries). `--stage` defaults to the run's current stage; `--said` may be the verbatim or the path to the file that holds it, and an empty `--said` is refused because an empty record is not a touchpoint.
- **`forge-state status`** prints every human entry under the gate table (date, who, channel, stage, the quoted verbatim). A run with none prints `HUMAN: none yet, all-synthetic` in the same style as BLOCKING. Flagged, never blocked: `next` and its exit codes are unchanged.
- **`forge-state scan --verbose`** adds one line counting tracked runs past Stage 1 with no human entry. Quiet otherwise, so the session-start hook is unchanged.

### Changed
- `init`'s body template: the "one real-human touchpoint" prose section is now a "Human touchpoint" pointer at the field and the command, so the prose and the frontmatter cannot disagree.
- `FAMILY-RULES.md` F5 carries the command and what `status`, `next`, and `scan` do with it.

## [1.4.0] — 2026-09-11

Two families in one release: the ads pipeline, and the job pipeline registered as-is.

### Added
- **The `ads` family** registered in `FAMILIES` in `scripts/forge_state.py` and in the family table of `FAMILY-RULES.md`: `/forge-ads`, manifest `ADS-STATE.md`, run directory `<property or client root>/ads/<slug>`, six stages (intake and a measurement gate that refuses to start until the conversion event fires on the destination page and is proven from the raw source; plan with the kill and scale rules written before any creative; creative and destination gated two-sided with an in-house veto on claims and policy; launch built paused with the go recorded; the 7-day read that executes the plan's own rules; the 28-day read and write-back). The claim: one-shot paid acquisition, even if you can't buy media. The family's SKILL.md is maintainer-side; this repo ships the registration so `forge-state init --family ads` works.
- **The `job` family** registered the same way: `/job-apply`, manifest `JOB-STATE.md`, run directory `<job-search root>/output/<slug>`, seven stages taken from the existing skill unchanged (source, read the form first, research, tailor, synth gate on both documents, packet, submit on an explicit go). The claim: one-shot ready-to-send application, even if you can't write about yourself. No rewrite; the pipeline already had the Forge shape and only lacked state.

### Changed
- `FAMILY-RULES.md`: the family table carries nine families; the routing paragraph sends ad spend to `/forge-ads` and applications to `/job-apply`; F0 lists both claims. The "planned" line is gone because the queue of families is empty.

## [1.3.2] — 2026-09-10

### Added
- **The `client` family** registered in `FAMILIES` in `scripts/forge_state.py` and in the family table of `FAMILY-RULES.md`: `/forge-client`, manifest `CLIENT-STATE.md`, run directory `<clients root>/<slug>`, six stages (discovery and the money step; proposal gated two-sided with an in-house veto, then signed and paid; shoot and edit spec, the shoot, the cut; delivery under a revision cap; invoice, then paid; testimonial, case study, write-back). The claim: one-shot paid client work, even if you've never run an agency. The family's SKILL.md is maintainer-side; this repo ships the registration so `forge-state init --family client` works.

## [1.3.1] — 2026-09-10

### Added
- **The `offer` family** registered in `FAMILIES` in `scripts/forge_state.py` and in the family table of `FAMILY-RULES.md`: `/forge-offer`, manifest `OFFER-STATE.md`, run directory `<project>/offers/<slug>`, seven stages (brief and the money step, CEP from the audience's own words, offer with a two-sided gate, build the thing, landing page and email sequence, launch with the payment path test-purchased first, measure at 28 days). The claim: one-shot owned revenue, even if you can't sell. The family's SKILL.md is maintainer-side; this repo ships the registration so `forge-state init --family offer` works.

## [1.3.0] — 2026-09-10

One rulebook, deltas per family.

### Added
- **`FAMILY-RULES.md`**: the rules every Forge family inherits, written once (F0 to F16: the claim, never run from `~`, compute and delegate-down, honest verdicts, first-party is a hypothesis, real signal over simulation with one named human per run, gates and the manifest, the run does not stop, the gate calibration kit, the copy gate, seam discipline, Reggie, artifacts, confidentiality, numbers, Stage 5 write-back, session economics). Each family's SKILL.md now says "inherits FAMILY-RULES.md" and carries only what differs; a rule whose body moved keeps its number and points at its F-number, so every existing cross-reference still resolves. The file ends with a grep that proves no family has grown its own copy back.
- **The channel line (F15).** Stage 5 of every family carries one tracked checklist line: the publishable artifact this run produced (for the maintainer, the AI channel), or an explicit `none`. Never a gate.

### Changed
- `SKILL.md` operating rules 1 to 7, 9, 10, and 14 are one-line pointers into the rulebook; Reggie's canon, the run modes, the frame check, and the Stage 2 approval narrowing stay here because they are software-specific.

## [1.2.0] — 2026-09-10

Forge advances like GSD instead of stopping like a memo.

### Added
- **`forge-state`** (`scripts/forge_state.py`): the pipeline's machine state lives in YAML frontmatter at the top of `FORGE-STATE.md`, exactly like GSD's `.planning/STATE.md`. `next` prints the single next stage and exits 2 while a blocking gate is owed, 3 when a gate has FAILED and needs a decision. `gate` records every transition and refuses to pass a later stage while an earlier blocking one is unresolved; a waiver needs a reason. `scan` names any run idle a day or more with a gate owed (wire it into a session-start hook). `init` adds frontmatter to an existing prose manifest. Families for the sibling pipelines (gtm, yt, research, content, games) are registered in `FAMILIES`.
- **Rule 14 — Forge does not stop.** STOP means exactly three things: a human-only input, an irreversible or outward-facing action, or a verdict that ends the run. Everything else is work, and Forge does the work. Every stage ends with a GSD-style paste-block.
- **Stage 0A — intended-use intake (blocking).** Five questions before any research or verdict, because a wrong run mode silently deletes whole stages.

### Changed
- Stage 2's approval beat is now exactly one thing: show the GSD PLAN before an executor touches code. The 2026-07-20 wording ("Forge STOPS at each stage boundary") over-corrected into a run that waited a day for a go nobody knew it wanted.
- Rule 5 ("gates block") now names its mechanism.

## [1.1.0] — 2026-07-09

First self-updating release. Forge now carries a changelog and an in-place updater (`/forge-update`), and gained a full go-to-market front end.

### Added
- **Stage G — GTM & Founder-Resource Fit** (the new first gate). Choose the optimal go-to-market from the founder's real resources *before* hunting a product: audience, budget, distribution, skills-as-distribution, time. Optimizes for time-to-income (match the offer type to current reach — high-ticket-first when there's no audience), outputs a roadmap to full-time income, and wires an audience-first handoff so a "build software" run can honestly pause on a content play when that's the faster path. Includes a founder-profile intake (questionnaire + data-mining) for cold users.
- **Stage H — Hunt + Tournament.** Discover the winning idea across the open internet instead of only validating one you already have: parallel pain-hunt, independent quote verification, and a scored tournament with advocate/skeptic judges. Aim the hunt at the founder's unfair advantage — an open hunt lands in red oceans.
- **Company-Builder autonomous mode.** The whole pipeline from a single goal-prompt: never-ask, done-when-the-definition-of-done-is-met. Delegate-down (the session plans/delegates/reviews; workers are cheaper models). Ships with a master-prompt reference.
- **Stage 2B — Brand system.** Name + domain-availability check, logo generation loop, type system, and brand guidelines.
- **Stage 5 launch assets + stranger-test recap.** Product-demo video, founder video, packaged docs, and a single recap page a stranger can open to understand, run, and demo the whole thing.
- **Stage 1 red-team swarm** for market candidates (skeptics by attack surface; surviving fixes applied back).
- **Operating rule — validate the frame before spending; real-signal over simulation; founder-advantage input.** The moat lives in rare skill intersections, not in "uses AI" (leverage is not a moat).
- **`/forge-update`, `VERSION`, and this changelog** — Forge can now update itself and tell you what changed.
- **SessionStart update nudge** — `scripts/forge-update-check.sh` prints a one-line "update available" notice at session start when you're behind (throttled to one network fetch per day, silent on any failure). `install.sh` offers to register it as an opt-in hook.

### Fixed
- Self-review pass (Forge run through Forge before release): resolved a contradiction between autonomous "never-ask" and the founder-fuel input (the profile is now captured at intake), fixed broken cross-references and a false artifact-sort claim, added missing mode-table and state-seed rows, wired the dangling audience-first branch, and cut ~15% bloat.

## [1.0.0] — 2026-07-06 → 2026-07-07

Initial Forge. Honest 3-verdict validation (BUILD FOR SELF / BUILD FOR MARKET / DON'T BUILD) in front of a GSD build engine, panel-scored synthetic usability rounds to 9/10, a real-world field test, and ship + learnings. Gate-calibration kit (ground-truth block, calibrated anchors, plateau rule), the FORGE-STATE.md resume-cold manifest, five-gate seam discipline, and Reggie the adversarial agent.
