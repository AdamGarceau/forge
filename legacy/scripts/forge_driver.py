#!/usr/bin/env python3
"""forge-state run: the driver. The command IS the step, the way GSD's execute-phase is.

The founder, 2026-10-18: "Forge is supposed to act like a state machine like GSD. It hasn't done that."
The watchdog that morning: 7 runs DONE_UNRECORDED (work happened, state never moved), ~6
RESUMABLE with nobody running them, 6 runs in one project parked on a failed gate 3 with no
re-run. forge-state was a ledger plus a nag: it said what was next, then advancing depended on
a model remembering SKILL.md and calling `gate pass` itself.

The driver closes that loop:

    reconcile   every owed gate whose artifacts verify on disk is recorded as passed, with the
                evidence. One that doesn't verify is left alone: it never invents a pass.
    loop        next stage -> a fresh worker runs it with that stage's prompt from references/
                -> the stage's checks run on the artifacts -> the DRIVER records pass or fail
                -> on fail, up to 2 fix rounds, then BLOCKED (gate fail, exit 3)
    human gate  a check that only a person can clear ("HUMAN: ...") or a worker's ASK.md stops
                the run with ONE exact ask (what, on what device, what counts as pass), recorded
                in the frontmatter `asks:` list. Exit 2.

The same checks guard `forge-state gate K pass` by hand (forge_state.cmd_gate): a pass that
doesn't verify is refused unless the founder's words come with it (--founder-said, 3+ words).

Exit codes: 0 complete / --until reached, 1 usage, 2 waiting on a human, 3 BLOCKED,
4 the run's spend cap is reached (FORGE_RUN_BUDGET), 5 the machine is busy (whats-running
--gate refused a heavy stage).

2026-12-15 (Forge review, items 1, 3, 4):
    gtm runs are driven too. Stage M (a live way to pay) and Stage R (the 28-day revenue
    read) are checked here; formats in references/gtm-money-step.md.
    Cost: each stage has a model and a budget (STAGE_MODEL, STAGE_BUDGET), fix rounds get half
    the budget, and the run stops at FORGE_RUN_BUDGET dollars (default 40), recorded as
    `spend_usd` in the manifest. The worker gets its stage's section pasted into the prompt,
    not the whole SKILL.md.
"""
import datetime as dt
import fcntl
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import forge_mvp as mvp  # noqa: E402
import forge_spec as sp  # noqa: E402

FIX_ROUNDS = 2
ASK = "ASK.md"
VERDICTS = ("DON'T BUILD", "DONT BUILD", "BUILD FOR SELF", "BUILD FOR MARKET")

# stage -> (reference file, section heading) the worker reads. Games stages live in /forge-games.
GAMES_SKILL = os.path.join(os.path.dirname(SKILL), "forge-games", "SKILL.md")
REFS = {
    "software": {
        "G": ("references/stages-front.md", "Stage G"), "H": ("references/stages-front.md", "Stage H"),
        "0": ("references/stages-front.md", "Stage 0"), "0A": ("references/stages-front.md", "STAGE 0A"),
        "1": ("references/stages-front.md", "Stage 1"), "S": ("references/stage-spec.md", "Stage S"),
        "2": ("references/stages-build.md", "Stage 2"), "2H": ("references/stage-hardening.md", "Stage 2H"),
        "2B": ("references/stages-build.md", "Stage 2B"), "3": ("references/stages-build.md", "Stage 3"),
        "4": ("references/stages-build.md", "Stage 4"), "5": ("references/stages-build.md", "Stage 5"),
    },
    "games": {k: (GAMES_SKILL, "Stage " + k) for k in ("0", "1", "T", "P", "S", "V", "2", "3'", "4", "5")},
}
REFS["games"].update({"G": REFS["software"]["G"], "H": REFS["software"]["H"]})
# gtm stages live in /forge-gtm (its own skill on the Mac); the money stages live here.
GTM_SKILL = os.path.join(os.path.dirname(SKILL), "forge-gtm", "SKILL.md")
MONEY_REF = "references/gtm-money-step.md"
REFS["gtm"] = {k: (GTM_SKILL, "Stage " + k) for k in ("0", "1", "2", "3", "4", "5")}
REFS["gtm"].update({"M": (MONEY_REF, "Stage M"), "R": (MONEY_REF, "Stage R")})
MVP_REF = "references/mvp90-gates.md"

# gtm artifacts, by stage: the first name is the one a worker is told to write; the rest are the
# names earlier runs used, so reconcile can still find them.
GTM_ARTIFACTS = {
    "0": ("00-brief.md", "00-*.md", "*brief*.md"),
    "1": ("01-cep-icp.md", "01-*.md", "*cep*.md", "*icp*.md"),
    "2": ("02-strategy.md", "02-*.md", "*strateg*.md"),
    "M": ("M-MONEY-STEP.md",),
    "3": ("03-copy.md", "03-*.md", "copy/*.md", "*copy*.md"),
    "4": ("04-launch-plan.md", "04-*.md", "*launch-plan*.md", "*assembl*.md"),
    "5": ("05-review.md", "05-*.md", "*review*.md"),
    "R": ("R-28-DAY-READ.md",),
}
MONEY, READ = GTM_ARTIFACTS["M"][0], GTM_ARTIFACTS["R"][0]
PAY_PATHS = ("pre-order", "preorder", "live checkout", "checkout", "deposit", "waitlist")
DECISIONS = ("scale", "fix", "kill")
READ_DAYS = 28

# cost (2026-12-15): the driver used to run every stage on sonnet at $8 with up to 3 tries.
# Stages that only capture or write back run on haiku; the build and the judgment seams keep
# sonnet and the bigger budget. FORGE_STAGE_MODELS="0=haiku,5=sonnet" overrides per stage;
# FORGE_WORKER_MODEL / FORGE_WORKER_BUDGET override every stage.
DEFAULT_MODEL, DEFAULT_BUDGET = "sonnet", 4.0
STAGE_MODEL = {"0": "haiku", "5": "haiku", "R": "haiku"}
STAGE_BUDGET = {"1": 8.0, "S": 8.0, "2": 8.0, "2H": 8.0, "3": 8.0, "V": 8.0}
RUN_BUDGET = 40.0

# heavy stages wait for the machine (CLAUDE.md compute rule 6)
LANES = {"1": "ollama", "3": "ollama"}


def today():
    return dt.date.today().isoformat()


def _fs():
    import forge_state
    return forge_state


def rd(root, rel):
    return sp.rd(os.path.join(root, rel))


def humans_at(st, stage, passing=True):
    """Human entries at a stage. A gate clears only on one recorded with `human --passes`: the
    2026-10-18 Pookemon dry run had ~40 entries at Stage V (bug reports, asks) and none was a verdict."""
    return [h for h in _fs().humans(st) if h.get("stage") == stage and sp.words(h.get("said", "")) >= 3
            and (h.get("passes") or not passing)]


def _exists(root, rel, what, min_words=0):
    t = rd(root, rel)
    if t is None:
        return ["no %s (%s)" % (rel, what)]
    if sp.words(t) < min_words:
        return ["%s is under %d words (%s)" % (rel, min_words, what)]
    return []


def _gsd_logged(root, body):
    errs = []
    if not os.path.exists(os.path.join(root, ".planning", "ROADMAP.md")):
        errs.append("no .planning/ROADMAP.md: Stage 2 is a GSD run (HARD GSD GATE 1)")
    if not re.search(r"/gsd-[a-z]", body or ""):
        errs.append("FORGE-STATE.md logs no /gsd-* command with its commits (HARD GSD GATE 2)")
    rm = rd(root, os.path.join(".planning", "ROADMAP.md")) or ""
    open_ = re.findall(r"^\s*- \[ \]\s*\**(Phase[^*\n-]*)", rm, re.M) + \
        re.findall(r"^#{1,4}\s*(Phase[^\n]*?)\s*(?:\u25fb|\u2b1c|\u25a1)", rm, re.M)
    if open_:
        errs.append(".planning/ROADMAP.md has %d phase(s) not complete: %s" % (
            len(open_), "; ".join(x.strip()[:40] for x in open_[:4])))
    return errs


def _field_test(root, st, stage):
    errs = mvp.real_target_errs(root)
    ft = rd(root, os.path.join(".planning", "FIELD-TEST.md"))
    if ft is None:
        errs.append(("" if humans_at(st, stage) else "HUMAN: ")
                    + "no .planning/FIELD-TEST.md (the punch list from the founder's real use)")
    elif re.search(r"^\s*[-*]\s*\[ \]", ft, re.M):
        errs.append(".planning/FIELD-TEST.md still has open punch-list items")
    if not humans_at(st, stage):
        errs.append("HUMAN: The founder has not said it worked for its real job (forge-state human founder --stage %s "
                    "--passes --how ... --said \"<their words>\")" % stage)
    return errs


def stage_errors(root, st, k, body=None):
    """Problems with stage k's artifacts; [] means the gate may pass. "HUMAN:" ones need a person."""
    fam = st.get("family", "software")
    mode = st.get("mode", "full")
    if body is None:
        body = _fs().load(root)[1]
    if fam == "gtm":
        return gtm_errors(root, st, k)
    v = "validation/"
    if k == "G":
        return _exists(root, v + "G-gtm-roadmap.md", "Stage G GTM roadmap", 40)
    if k == "H":
        return _exists(root, v + "H3-tournament.md", "Stage H tournament result", 40)
    if k == "0":
        errs = _exists(root, v + "00-idea.md", "the idea and its kill criteria", 40)
        if not errs and not re.search(r"kill criteria", rd(root, v + "00-idea.md"), re.I):
            errs.append("validation/00-idea.md has no kill criteria (written before research)")
        return errs
    if k == "0A":
        t = rd(root, v + "00-idea.md") or ""
        said = humans_at(st, "0A") or st.get("mode") == "autonomous"
        if sp.words(sp.section(t, "Intended use")) < 20:
            if said:
                return ["validation/00-idea.md has no `## Intended use`: write the founder's recorded 0A answers there"]
            return ["HUMAN: validation/00-idea.md has no `## Intended use` answers from the founder (the five 0A questions)"]
        if not said:
            return ["HUMAN: the 0A answers are the founder's, not a worker's: record them (forge-state human founder "
                    "--stage 0A --passes --how chat --said \"<his answers>\")"]
        return []
    if fam == "software" and k in ("1", "3", "4", "5"):
        import forge_trial          # bounded private build: see references/build-experiments.md
        if forge_trial.active(root, st):
            if k == "1":
                return forge_trial.check(root, st, sys.modules[__name__])
            return ["HOLD: private trial only. Full market review required before external testing or release."]
    if k == "1":
        errs = []
        for f in ("01-expert-panel.md", "02-cep-external-signal.md", "03-synth-survey-report.md",
                  "03-personas.md", "04-refutation.md", "05-verdict.md", "06-gap-map.md"):
            if fam == "games" and f in ("01-expert-panel.md", "02-cep-external-signal.md", "06-gap-map.md",
                                        "03-synth-survey-report.md"):
                continue                       # games compress Stage 1 (forge-games Stage 1)
            errs += _exists(root, v + f, "Stage 1 artifact")
        verdict = (rd(root, v + "05-verdict.md") or "").upper().replace("’", "'")
        if verdict and not any(x in verdict for x in VERDICTS):
            errs.append("validation/05-verdict.md names none of the three verdicts")
        return errs + mvp.mode_errs(root)
    if k == "S":
        return sp.spec_check(root, mode, fam)
    if k == "2H":
        import forge_verify as fv
        return fv.hardening_check(root, mode, builder=st.get("builder_session", ""))
    if k == "2B":
        return _exists(root, "brand/guidelines.md", "brand guidelines", 40)
    if k == "5":
        return [] if _fs().outcomes(st) else ["no graded outcome (forge-state outcome score|ship|field ...)"]
    if fam == "software":
        if k == "2":
            errs = _gsd_logged(root, body)
            if mode != "autonomous" and not humans_at(st, "2"):
                errs.append("HUMAN: The founder has not approved the GSD plan (the one approval beat in Stage 2)")
            return errs
        if k == "3":
            return mvp.usability_errs(root, mode) + mvp.handoff_errs(root, st) + mvp.ship_errs(root, st)
        if k == "4":
            return _field_test(root, st, "4")
    if fam == "games":
        if k == "T":
            return mvp.real_target_errs(root)          # the toolchain runs on the real hardware
        if k in ("P", "V", "3'"):
            return [] if humans_at(st, k) else [
                "HUMAN: Stage %s is a real-human call (%s); record it: forge-state human <who> --stage \"%s\" "
                "--passes --how ... --said \"...\"" % (k, {"P": "is the core loop fun?", "V": "would you play this slice?",
                                                  "3'": "a real playtest"}[k], k)]
        if k == "2":
            return _gsd_logged(root, body) + mvp.handoff_errs(root, st)
        if k == "4":
            return _field_test(root, st, "4")
    return ["the driver has no check for stage %r; ask the founder (--founder-said)" % k]


# --------------------------------------------------------------------------- gtm (2026-12-15)
def gtm_file(root, k):
    """The first file on disk matching stage k's artifact names, or None."""
    for pat in GTM_ARTIFACTS.get(k, ()):
        hits = sorted(glob.glob(os.path.join(root, pat)))
        if hits:
            return os.path.relpath(hits[0], root)
    return None


def _digit(s):
    return bool(re.search(r"\d", s or ""))


def _date(s):
    try:
        return dt.date.fromisoformat((s or "").strip()[:10])
    except ValueError:
        return None


def money_errs(root, st):
    """Stage M: an offer, a price and a way to pay, live on the founder's yes. Formats: references/gtm-money-step.md."""
    t = rd(root, MONEY)
    if t is None:
        return ["no %s: the offer, the price, the pay path, the kill rule (references/gtm-money-step.md)" % MONEY]
    errs = []
    if sp.words(sp.field(t, "Offer")) < 3:
        errs.append("%s needs `Offer: <what the buyer gets>` (3+ words)" % MONEY)
    if not _digit(sp.field(t, "Price")):
        errs.append("%s needs `Price: <amount, one-time or per month>`" % MONEY)
    path = sp.field(t, "Pay path").lower()
    if not any(path.startswith(x) for x in PAY_PATHS):
        errs.append("%s needs `Pay path:` pre-order, deposit, live checkout or waitlist" % MONEY)
    elif path.startswith("waitlist") and sp.words(sp.field(t, "Why not pre-order")) < 8:
        errs.append("%s: a waitlist takes no money; say why a pre-order or deposit won't work "
                    "(`Why not pre-order:` 8+ words)" % MONEY)
    if not _digit(sp.field(t, "Target at 28 days")):
        errs.append("%s needs `Target at 28 days: <paid orders or deposits>`" % MONEY)
    if not _digit(sp.field(t, "Kill rule")):
        errs.append("%s needs `Kill rule: <the number at 28 days under which the offer changes or stops>`" % MONEY)
    if errs:
        return errs
    live = _date(sp.field(t, "Live since"))
    if not humans_at(st, "M") or live is None or live > dt.date.today():
        errs.append("HUMAN: the pay path goes live only on the founder's yes (it publishes and can take money). "
                    "When it is live, set `Live since: YYYY-MM-DD` in %s and record their words: forge-state "
                    "human founder --stage M --passes --how chat --said \"<their words>\"" % MONEY)
    return errs


def read_errs(root, st):
    """Stage R: the revenue read, no sooner than 28 days after the pay path went live."""
    live = _date(sp.field(rd(root, MONEY) or "", "Live since"))
    if live is None:
        return ["%s has no `Live since:` date; Stage M comes first" % MONEY]
    due = live + dt.timedelta(days=READ_DAYS)
    t = rd(root, READ)
    if dt.date.today() < due and t is None:
        return ["HUMAN: the 28-day read is due %s (28 days after the pay path went live on %s); "
                "run forge-state run again then" % (due.isoformat(), live.isoformat())]
    if t is None:
        return ["no %s: visitors, signups, paid orders, revenue, decision (references/gtm-money-step.md)" % READ]
    errs = []
    on = _date(sp.field(t, "Read on"))
    if on is None or on < due:
        errs.append("%s needs `Read on: YYYY-MM-DD`, on or after %s" % (READ, due.isoformat()))
    for f in ("Visitors", "Paid", "Revenue"):
        if not _digit(sp.field(t, f)):
            errs.append("%s needs `%s: <number from the checkout or analytics>`" % (READ, f))
    if not any(sp.field(t, "Decision").lower().startswith(d) for d in DECISIONS):
        errs.append("%s needs `Decision:` scale, fix or kill (by the kill rule in %s)" % (READ, MONEY))
    if sp.words(sp.field(t, "Source")) < 2:
        errs.append("%s needs `Source: <where the numbers came from>` (a checkout or analytics export, "
                    "never an estimate)" % READ)
    return errs


def gtm_errors(root, st, k):
    if k == "M":
        return money_errs(root, st)
    if k == "R":
        return read_errs(root, st)
    if k not in GTM_ARTIFACTS:
        return ["the driver has no check for gtm stage %r; ask the founder (--founder-said)" % k]
    f = gtm_file(root, k)
    if f is None:
        return ["no stage %s artifact (write %s)" % (k, GTM_ARTIFACTS[k][0])]
    errs = _exists(root, f, "gtm stage %s" % k, 40)
    if k == "5" and not errs and not _fs().outcomes(st):
        errs.append("no graded outcome (forge-state outcome score|ship ...)")
    return errs


def evidence(root, k):
    """The artifact files behind a pass, newest first, for the gate note."""
    names = {"G": ["validation/G-gtm-roadmap.md"], "H": ["validation/H3-tournament.md"],
             "0": ["validation/00-idea.md"], "0A": ["validation/00-idea.md"],
             "1": ["validation/05-verdict.md", "validation/04-refutation.md"],
             "S": ["SPEC.md", "SPEC-REVIEW.md", "GLOSSARY.md"], "2": [".planning/ROADMAP.md"],
             "2H": ["HARDENING.md"], "2B": ["brand/guidelines.md"],
             "3": [mvp.ICP_WALK, mvp.DEAD_CONTROLS, mvp.REAL_TARGET, mvp.DOMAIN_TRUTH],
             "4": [".planning/FIELD-TEST.md", mvp.REAL_TARGET], "T": [mvp.REAL_TARGET],
             "M": [MONEY], "R": [READ]}.get(k, [])
    if k == "3":
        names = names + [mvp.SHIP_CHECKS]
    out = []
    for n in names:
        p = os.path.join(root, n)
        if os.path.exists(p):
            out.append("%s (%s)" % (n, dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%m/%d")))
    return ", ".join(out) or "human record"


# --------------------------------------------------------------------------- state writes
def write(root, fn):
    """Lock the run, re-read the state under the lock, apply fn(st, body), save. Returns st."""
    fs = _fs()
    with open(os.path.join(root, ".forge-state.lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        st, body, path = fs.load(root)
        fn(st, body)
        fs.save(root, st, body, path)
        return st


def record(root, k, state, note, next_action=None):
    def fn(st, body):
        st["gates"][k] = {"state": state, "since": today(), "note": note}
        if state in ("pass", "n/a"):
            st["asks"] = [a for a in (st.get("asks") or []) if a.get("stage") != k] or None
        if next_action:
            st["next_action"] = next_action
        if st.get("parked"):
            st["parked"] = None
    return write(root, fn)


# --------------------------------------------------------------------------- reconcile (A3)
def reconcile(root, st, dry=False, out=print):
    """Record a pass for every owed gate whose artifacts verify right now; stop at the first
    blocking one that doesn't. Never invents a pass."""
    fs = _fs()
    f = fs.family(st)
    body = fs.load(root)[1]
    done = []
    for k in f["order"]:
        g = st["gates"].get(k, {})
        if g.get("state", "pending") in fs.RESOLVED:
            continue
        errs = stage_errors(root, st, k, body)
        if errs:
            if f["blocking"][k]:
                break
            continue
        ev = evidence(root, k)
        done.append((k, ev))
        out("RECONCILE  Stage %-3s %s -> pass   (artifacts verify: %s)%s"
            % (k, g.get("state", "pending"), ev, "  [dry-run: not written]" if dry else ""))
        if not dry:
            st = record(root, k, "pass", "reconciled by forge-state run: artifacts verify (%s)" % ev)
        else:
            st["gates"][k] = dict(g, state="pass")      # in memory only, so later stages plan right
    return done, st


# --------------------------------------------------------------------------- policy
def skip_reason(root, st, k):
    """Non-blocking stages the mode table skips. The driver may record n/a on these only."""
    mode, verdict = st.get("mode", "full"), (st.get("verdict") or "").upper()
    if k in ("G", "H", "2B") and mode == "speed-run":
        return "speed-run skips Stage %s (SKILL.md mode table)" % k
    if k == "H" and not os.path.exists(os.path.join(root, "validation", "H1-pain-hunt.md")):
        return "no hunt: the idea was in hand"
    if k == "2B" and "MARKET" not in verdict:
        return "Stage 2B runs on BUILD FOR MARKET only"
    if k == "G" and "SELF" in verdict:
        return "Stage G skipped for a personal tool"
    return ""


def pending_ask(root, st, k):
    """A worker's ASK.md for stage k with no human answer recorded since it was written."""
    t = rd(root, ASK)
    if t is None:
        return None
    if sp.field(t, "Stage").strip("` ") not in ("", k):
        return None
    since = dt.date.fromtimestamp(os.path.getmtime(os.path.join(root, ASK))).isoformat()
    if any(h.get("when", "") >= since for h in humans_at(st, k, passing=False)):
        return None
    return {"stage": k, "ask": sp.field(t, "Ask") or t.strip()[:300], "device": sp.field(t, "Device") or "chat",
            "pass": sp.field(t, "Pass when") or "The founder answers; the worker continues"}


def human_ask(root, st, k, errs):
    """The ONE exact ask for a human gate: what to do, on what device, what counts as pass."""
    a = pending_ask(root, st, k)
    if a:
        return a
    fs = _fs()
    name = fs.family(st)["names"].get(k, k)
    jobs = ", ".join(mvp.core_jobs(root)) or "the core jobs in SPEC.md"
    mode = sp.field(rd(root, "validation/05-verdict.md") or "", "Delivery mode")
    dev = sp.field(rd(root, mvp.REAL_TARGET) or "", "Device") or (
        "the real device it ships on (%s)" % mode if mode else "the real device or real data it is for")
    first = errs[0][len("HUMAN:"):].strip()
    if k == "0A":
        return {"stage": k, "device": "chat", "ask": "Answer the five intended-use questions (who it's for beyond "
                "you; any money stake; upset if someone else sold it; a second operator; what you'd regret in six "
                "months). One line each.", "pass": "the answers are under ## Intended use in validation/00-idea.md"}
    if k == "M":
        return {"stage": k, "device": "chat", "ask": "Read %s (offer, price, pay path, kill rule) and say go "
                "to put the pay path live, or what to change. Going live publishes a page that can take money."
                % MONEY, "pass": "the pay path is live, `Live since:` is set, and your words are recorded with "
                "forge-state human founder --stage M --passes"}
    if k == "R":
        return {"stage": k, "device": "calendar", "ask": first, "pass": "%s written from the checkout's own "
                "numbers on or after the due date" % READ}
    if k == "2":
        return {"stage": k, "device": "Mac", "ask": "Read the GSD plan (.planning/ROADMAP.md and the current "
                "PLAN.md) and say approve, or what to change.", "pass": "your words recorded: forge-state human "
                "The founder --stage 2 --passes --how chat --said \"<your words>\""}
    if k == "4":
        return {"stage": k, "device": dev, "ask": "Use it for its real job (%s) on %s. Screenshot or screen-record "
                "each job into %s/proof/. Tell the operator what broke or is missing for the job (a fix) and what you'd add "
                "later (a feature)." % (jobs, dev, os.path.basename(root)),
                "pass": "proof newer than the last build, FIELD-TEST.md punch list empty, and your words recorded "
                        "with forge-state human founder --stage 4 --passes"}
    if any("REAL-TARGET" in e or "proof" in e.lower() or "device" in e.lower() for e in errs):
        return {"stage": k, "device": dev, "ask": "On %s, install the current build, do %s, and screenshot or "
                "screen-record each one; drop the files in %s/proof/." % (dev, jobs, os.path.basename(root)),
                "pass": "proof files newer than the last build, listed in REAL-TARGET.md (%s)" % first[:80]}
    return {"stage": k, "device": "in person", "ask": "Stage %s (%s): %s" % (k, name, first), "pass": first}


def stop_human(root, st, k, errs, dry=False, out=print):
    a = human_ask(root, st, k, errs)
    a["since"] = today()
    out("\nWAITING ON FOUNDER  Stage %s" % k)
    out("  Do:      %s" % a["ask"])
    out("  Where:   %s" % a["device"])
    out("  Pass:    %s" % a["pass"])
    if dry:
        return 2

    def fn(s, body):
        asks = [x for x in (s.get("asks") or []) if x.get("stage") != k]
        s["asks"] = asks + [a]
        s["next_action"] = "WAITING ON FOUNDER (Stage %s): %s" % (k, a["ask"])
        if k == "4" and not s.get("handoff"):            # the first time the founder gets it for real
            s["handoff"] = {"date": today(), "stage": k}
    write(root, fn)
    return 2


# --------------------------------------------------------------------------- the worker
def stage_text(path, head):
    """Stage `head`'s own section from path: its `## <head>` heading up to the next `## `. The
    worker gets this pasted in, so it doesn't read a 60KB SKILL.md for one stage (2026-12-15)."""
    text = sp.rd(path) or ""
    pat = re.compile(r"^##\s+%s(?![0-9A-Za-z])" % re.escape(head), re.I)
    out, on, fenced = [], False, False
    for line in text.splitlines():
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
        if not fenced and re.match(r"##\s", line):
            if on:
                break
            on = bool(pat.match(line))
        if on:
            out.append(line)
    return "\n".join(out).strip()


def worker_prompt(root, st, k, errs, rnd, answer=""):
    fs = _fs()
    f = fs.family(st)
    ref, head = REFS.get(f["name"], REFS["software"]).get(k, ("SKILL.md", "Stage " + k))
    ref = ref if os.path.isabs(ref) else os.path.join(SKILL, ref)
    if not os.path.exists(ref):              # the product copy keeps its stages inline in SKILL.md
        ref = os.path.join(SKILL, "SKILL.md")
    body = stage_text(ref, head)
    rules = os.path.join(SKILL, "references", "operating-rules.md")
    reads = ["%s/%s for the gate formats" % (SKILL, MVP_REF)] if f["name"] != "gtm" else []
    rule_text = ""
    if os.path.exists(rules):
        reads.insert(0, rules)
    elif f["name"] != "gtm":                 # the product copy keeps its rules inline in SKILL.md
        rule_text = stage_text(os.path.join(SKILL, "SKILL.md"), "Operating rules")
    lines = [
        "[FORGE STAGE WORKER] run %s  (%s family, %s mode)" % (root, f["name"], st.get("mode", "full")),
        "Do Stage %s, %s, and nothing else. You are one step of the forge-state run state machine." % (k, f["names"][k]),
        ("Your stage's instructions are pasted below (from %s); read the rest of that file only if they "
         "point you there." % ref) if body else "Read first: %s (section \"%s\")." % (ref, head),
    ]
    if reads:
        lines.append("Also read: " + ", ".join(reads) + ".")
    if f["name"] == "gtm" and k in GTM_ARTIFACTS:
        lines.append("Write this stage's main artifact as %s/%s; the driver checks for that file."
                     % (root, GTM_ARTIFACTS[k][0]))
    lines += [
        "The driver checks your artifacts on disk and records the gate. Never run `forge-state gate`.",
        "If you need a decision or a physical action only the founder can give, write %s/%s with `Stage: %s`, "
        "`Ask: <one exact ask>`, `Device: <where>`, `Pass when: <what counts>`, then stop." % (root, ASK, k),
    ]
    if errs:
        lines.append("The gate currently refuses with:" if rnd == 0 else
                     "FIX ROUND %d of %d. The last attempt left these problems; fix exactly these:" % (rnd, FIX_ROUNDS))
        lines += ["  - " + e for e in errs[:20]]
    if answer:
        lines.append("The founder answered the open ask: %s" % answer)
    if rule_text:
        lines += ["", "----- Operating rules (every stage) -----", rule_text[:20000]]
    if body:
        lines += ["", "----- Stage %s instructions -----" % k, body[:20000]]
    return "\n".join(lines) + "\n"


def _env_map(name):
    out = {}
    for part in (os.environ.get(name) or "").split(","):
        k, _, v = part.partition("=")
        if k.strip() and v.strip():
            out[k.strip()] = v.strip()
    return out


def stage_model(k):
    return os.environ.get("FORGE_WORKER_MODEL") or _env_map("FORGE_STAGE_MODELS").get(k) \
        or STAGE_MODEL.get(k, DEFAULT_MODEL)


def stage_budget(k, rnd=0):
    """Dollars for one worker. A fix round gets half: it fixes a listed set of problems."""
    b = float(os.environ.get("FORGE_WORKER_BUDGET") or STAGE_BUDGET.get(k, DEFAULT_BUDGET))
    return round(b / 2, 2) if rnd else b


def run_budget():
    return float(os.environ.get("FORGE_RUN_BUDGET") or RUN_BUDGET)


def spent(st):
    try:
        return float(st.get("spend_usd") or 0)
    except (TypeError, ValueError):
        return 0.0


def worker_cost(stdout, budget):
    """total_cost_usd from `claude -p --output-format json`; the budget if it can't be read."""
    for line in reversed((stdout or "").strip().splitlines()):
        try:
            v = json.loads(line).get("total_cost_usd")
            if v is not None:
                return float(v)
        except (ValueError, AttributeError):
            continue
    return budget


def run_worker(root, prompt, k="", rnd=0):
    """Run one stage worker. Returns (exit code, dollars spent)."""
    budget = stage_budget(k, rnd)
    cmd = os.environ.get("FORGE_WORKER") or (
        "claude -p --model %s --output-format json --dangerously-skip-permissions --max-budget-usd %s"
        % (stage_model(k), budget))
    timeout = int(os.environ.get("FORGE_WORKER_TIMEOUT", "5400"))
    try:
        r = subprocess.run(shlex.split(cmd), input=prompt, cwd=root, capture_output=True, text=True, timeout=timeout)
        return r.returncode, worker_cost(r.stdout, budget)
    except subprocess.TimeoutExpired:
        return 124, budget


def add_spend(root, dollars):
    def fn(st, body):
        st["spend_usd"] = round(spent(st) + dollars, 2)
    return write(root, fn)


def lane_free(k):
    lane = LANES.get(k)
    if not lane:
        return True
    gate = os.environ.get("FORGE_GATE_CMD") or (shutil.which("whats-running") and "whats-running --gate")
    if not gate:
        return True
    return subprocess.run(shlex.split(gate) + [lane], capture_output=True).returncode == 0


def latest_answer(st, k):
    hs = humans_at(st, k, passing=False)
    return hs[-1].get("said", "") if hs else ""


def archive_ask(root):
    p = os.path.join(root, ASK)
    if os.path.exists(p):
        d = os.path.join(root, ".forge", "asks")
        os.makedirs(d, exist_ok=True)
        os.replace(p, os.path.join(d, "ASK-%s-%d.md" % (today(), int(os.path.getmtime(p)))))


def next_stage(st):
    fs = _fs()
    fl = fs.failed(st)
    if fl:
        return fl[0][0]
    p = fs.pending_any(st)
    return p[0][0] if p else None


# --------------------------------------------------------------------------- the loop (A1)
def plan(root, st, until=None, out=print):
    """--dry-run: what the driver would do from here. Changes nothing."""
    fs = _fs()
    f = fs.family(st)
    body = fs.load(root)[1]
    out("\nPLAN (dry-run, nothing written)")
    stop = False
    for k in f["order"]:
        g = st["gates"].get(k, {})
        state = g.get("state", "pending")
        if state in fs.RESOLVED:
            continue
        if not f["blocking"][k] and skip_reason(root, st, k):
            out("  Stage %-3s SKIP n/a   %s" % (k, skip_reason(root, st, k)))
            continue
        errs = stage_errors(root, st, k, body)
        hum = [e for e in errs if e.startswith("HUMAN:")]
        ask = pending_ask(root, st, k)
        tag = "NEXT" if not stop else "then"
        if ask or (errs and len(hum) == len(errs)):
            out("  %s Stage %-3s HUMAN GATE%s" % (tag, k, " (the run stops here)" if not stop else ""))
            stop_human(root, st, k, hum or ["HUMAN: " + (ask or {}).get("ask", "")], dry=True,
                       out=lambda s: out("    " + s.strip()) if s.strip() and not s.startswith("\nWAITING") else None)
        else:
            ref = REFS.get(f["name"], REFS["software"]).get(k, ("SKILL.md", ""))
            out("  %s Stage %-3s %s worker <- %s \"%s\" on %s, $%.2f then $%.2f per fix round; verify; up to %d "
                "fix rounds; then %s if still refused"
                % (tag, k, "RETRY (failed)" if state == "fail" else "WORKER", os.path.basename(ref[0]), ref[1],
                   stage_model(k), stage_budget(k), stage_budget(k, 1), FIX_ROUNDS, "a HUMAN ask" if hum else "BLOCKED"))
            if state == "fail" and g.get("note"):
                out("        was: %s" % g["note"][:140])
            for e in errs[:6]:
                out("        needs: %s" % e)
            if len(errs) > 6:
                out("        ... %d more" % (len(errs) - 6))
            if LANES.get(k):
                out("        heavy: waits on whats-running --gate %s" % LANES[k])
        stop = stop or f["blocking"][k]
        if until and k == until:
            out("  (--until %s: stop)" % until)
            break
    return 0


def cmd_run(root, st, body, path, args, out=print):
    fs = _fs()
    fam = st.get("family", "software")
    if fam not in fs.DRIVEN_FAMILIES:
        sys.exit("forge-state run drives %s runs; %s runs keep their own gates" % (", ".join(fs.DRIVEN_FAMILIES), fam))
    f = fs.family(st)
    until = getattr(args, "until", None)
    if until and until not in f["order"]:
        sys.exit("--until %r is not a stage of %s (%s)" % (until, f["cmd"], ", ".join(f["order"])))
    dry = getattr(args, "dry_run", False)
    out("forge-state run  %s  [%s · %s mode]" % (st.get("project"), f["cmd"], st.get("mode", "?")))
    if fam == "software":
        import forge_trial
        if forge_trial.active(root, st):
            return forge_trial.run(root, st, sys.modules[__name__], until, dry, out)
    _, st = reconcile(root, st, dry=dry, out=out)
    if dry:
        return plan(root, st, until, out)
    for _ in range(getattr(args, "max_steps", 40)):
        st, body, _p = fs.load(root)
        if until and st["gates"].get(until, {}).get("state") in fs.RESOLVED:
            out("--until %s reached." % until)
            return 0
        k = next_stage(st)
        if k is None:
            out("RUN COMPLETE: every stage resolved.")
            return 0
        if not f["blocking"][k] and skip_reason(root, st, k):
            record(root, k, "n/a", "driver: " + skip_reason(root, st, k))
            out("Stage %s: n/a (%s)" % (k, skip_reason(root, st, k)))
            continue
        errs = stage_errors(root, st, k, body)
        rnd = 0
        while True:
            if not errs:
                record(root, k, "pass", "verified by forge-state run: %s" % evidence(root, k),
                       next_action="forge-state run")
                out("Stage %s: pass  (verified: %s)" % (k, evidence(root, k)))
                break
            hum = [e for e in errs if e.startswith("HUMAN:")]
            if pending_ask(root, st, k) or len(hum) == len(errs):
                return stop_human(root, st, k, hum or errs, out=out)
            if rnd > FIX_ROUNDS:
                record(root, k, "fail", "BLOCKED after %d fix rounds: %s" % (FIX_ROUNDS, " | ".join(errs[:3])),
                       next_action="BLOCKED at Stage %s: see the gate note; fix by hand or the founder decides" % k)
                out("BLOCKED  Stage %s after %d fix rounds:" % (k, FIX_ROUNDS))
                for e in errs[:10]:
                    out("  - " + e)
                return 3
            if not lane_free(k):
                out("BUSY  Stage %s needs the %s lane; whats-running --gate refused. Re-run later." % (k, LANES[k]))
                return 5
            cap = run_budget()
            if spent(st) + stage_budget(k, rnd) > cap:
                note = "spend cap: $%.2f spent of $%.2f; the next worker could pass it" % (spent(st), cap)
                record(root, k, st["gates"].get(k, {}).get("state", "pending"), note,
                       next_action="SPEND CAP at Stage %s: raise FORGE_RUN_BUDGET or finish by hand" % k)
                out("SPEND CAP  Stage %s: $%.2f spent of $%.2f (FORGE_RUN_BUDGET). Nothing more runs." % (k, spent(st), cap))
                return 4
            answer = latest_answer(st, k) if os.path.exists(os.path.join(root, ASK)) else ""
            archive_ask(root) if answer else None
            out("Stage %s: worker%s on %s, up to $%.2f ..." % (k, "" if rnd == 0 else " (fix round %d)" % rnd,
                                                             stage_model(k), stage_budget(k, rnd)))
            _rc, cost = run_worker(root, worker_prompt(root, st, k, errs, rnd, answer), k, rnd)
            add_spend(root, cost)
            out("  spent $%.2f (run total $%.2f of $%.2f)" % (cost, spent(fs.load(root)[0]), cap))
            st, body, _p = fs.load(root)
            errs = stage_errors(root, st, k, body)
            rnd += 1
        if until and k == until:
            out("--until %s reached." % until)
            return 0
    out("max steps reached; re-run forge-state run")
    return 0


# --------------------------------------------------------------------------- stalls (gate 5)
def workspace_dirs(path=None):
    path = path or os.path.expanduser("~/WORKSPACE.md")
    home = os.path.expanduser("~")
    text = sp.rd(path) or ""
    out = []
    for m in re.findall(r"~/[A-Za-z0-9_.\-/]+", text):
        d = os.path.join(home, m[2:]).rstrip("/")
        if os.path.isdir(d) and d != home and d not in out:
            out.append(d)
    return out


def cmd_stalls(args, out=print):
    """Read-only: runs in ~/WORKSPACE.md projects untouched 14+ days, each with finish-or-kill."""
    fs = _fs()
    home = os.path.expanduser("~")
    seen, rows = set(), []
    for d in workspace_dirs(getattr(args, "workspace", None)):
        for mp in fs.find_manifests(d, maxdepth=3):
            run = os.path.dirname(mp)
            if run in seen:
                continue
            seen.add(run)
            st, _, _ = fs.load(run)
            if not st or st.get("family", "software") not in fs.DRIVEN_FAMILIES:
                continue
            stage = fs.derive_stage(st)
            idle = fs.age_days(st.get("updated"))
            if stage == "DONE" or idle < args.days:
                continue
            rows.append((idle, run, st, stage))
    rows.sort(key=lambda r: -r[0])
    out("FORGE STALLS: %d run%s untouched %d+ days (read-only; nothing is killed)"
        % (len(rows), "" if len(rows) == 1 else "s", args.days))
    for idle, run, st, stage in rows:
        rel = "~" + run[len(home):] if run.startswith(home) else run
        f = fs.family(st)
        out("  %3dd  %-34s Stage %s (%s)%s" % (idle, rel, stage, f["names"].get(stage, "?"),
                                                "  [parked]" if st.get("parked") else ""))
        out("        FINISH: cd %s && forge-state run    KILL: forge-state -C %s verdict \"KILLED: <why>\" --close"
            % (rel, rel))
    return 0


# --------------------------------------------------------------------------- hand-off score (gate 9)
def handoff_lines(st):
    h = st.get("handoff")
    if not h:
        return []
    after = [x for x in _fs().humans(st) if x.get("when", "") >= h.get("date", "")]
    fixes = [x for x in after if x.get("kind") == "fix"]
    feats = [x for x in after if x.get("kind") == "feature"]
    rounds = len({str(x.get("when", ""))[:10] for x in fixes})     # one round per day with a --fix
    return ["  🤝  HAND-OFF: %s · fix rounds since: %d · features: %d · 90%% bar (0-1 small fix rounds): %s"
            % (h.get("date"), rounds, len(feats), "met" if rounds <= 1 else "MISSED")]


def ask_lines(st):
    return ["  ⏳  WAITING ON FOUNDER (Stage %s, since %s): %s  [%s]  pass: %s"
            % (a.get("stage"), a.get("since"), a.get("ask"), a.get("device"), a.get("pass"))
            for a in (st.get("asks") or [])]
