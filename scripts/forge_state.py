#!/usr/bin/env python3
"""forge-state — make Forge advance like GSD instead of stopping like a memo.

THE PROBLEM THIS FIXES
----------------------
A founder, on a real run: "Forge isn't supposed to stop. Why did it stop!"

Because nothing could advance it. GSD keeps its machine state in the YAML
frontmatter of `.planning/STATE.md` (`stopped_at`, `status`, progress) and its
prose underneath, in ONE file, and a runner reads the frontmatter to decide what
is next. Forge kept a prose narrative that nothing could parse.

This does the same thing GSD does, for every Forge family:

    <manifest>.md        one file per run: YAML frontmatter (machine) + prose (human)
    forge-state next     the single next action; exit code says whether a gate blocks
    forge-state gate     records a transition (and refuses out-of-order passes; Stage S is
                         checked against SPEC.md / GLOSSARY.md / SPEC-REVIEW.md on disk)
    forge-state migrate --spec   opt a run begun before Stage S into it
    forge-state migrate --money  opt a gtm run begun before the money step (M, R) into it
    forge-state human    records the named real-human touchpoint (F5); status flags a run with none
    forge-state outcome  grades a prediction against its actual (F15); status flags a closing run with none
    forge-state scan     every run that has gone idle with a gate owed (session-start hook),
                         capped at WIP_CAP lines plus a one-line count of the rest;
                         --calibration tallies every graded prediction across every run
    forge-state park     stop a run nagging: PARKED runs never print in scan (mirrors the
                         backlog: no due date, not deleted). `unpark` brings it back; recording a gate
                         unparks it automatically, because work happened.
    forge-state focus    pin a run to the top of the capped scan list: this is one of the 3
                         things actually in flight.
    forge-state run      THE DRIVER (software, games, gtm; forge_driver.py): reconcile, then run each
                         owed stage as a fresh worker, verify its artifacts, record the gate, stop
                         only at a real human gate with one exact ask. --dry-run, --until <gate>.
    forge-state stalls   runs in ~/WORKSPACE.md projects untouched 14+ days, finish-or-kill each
    forge-state handoff  record the first hand-off; `human --fix|--feature` after it is the 90% score

THE WIP CAP (2026-09-13)
------------------------
16 stalled runs printed at every session start. Nobody can act on 16, so the list
trained everyone to scroll past it — the same failure the scan line was built to fix.
So scan now prints at most 3 (focused first, then FAILED, then most idle) and one line
counting the rest. The other 13 are not lost; they are `--all` away, and the honest move
is to `park` them. A run you have not touched in a week is not a queue item, it is a
decision you have not made.

The manifest is whatever the family already calls its resume-cold document:
FORGE-STATE.md (software, games), LAUNCH-STATE.md (gtm, either lens),
RESEARCH-STATE.md (research), CONTENT-STATE.md (content). (yt folded into gtm 2026-09-10.) The frontmatter is
the authority; the prose is the human's. `forge-state` never touches the prose.

v2 (2026-09-10, late): replaced the v1 FORGE-STATE.json sidecar. Two files that
describe one run drift, which is the exact disease this pipeline already had
with its two SKILL.md copies. `init` folds a leftover v1 JSON into the
frontmatter and removes it.

EXIT CODES (branch on these; they are the gate)
    0   nothing blocks: next stage is non-blocking work, or the run is complete
    1   usage / not a Forge project / refused transition
    2   a blocking gate is owed -- that is the next thing to run
    3   a gate FAILED -- a STOP: needs a decision (fix + re-run, waive with a
        reason, or end the run), not more work
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

VERSION = 2
LEGACY_JSON = "FORGE-STATE.json"

# How many stalled runs `scan` is allowed to print. Everything past it becomes one
# counted line. Raise it and you are back to a list nobody reads.
WIP_CAP = 3

# Every Forge family: slash command, manifest filename, pipeline in order.
# `blocking` = the run may not be called done while this stage is unresolved,
# and a LATER stage may not be passed while this one is pending or failed
# (without --force). Non-blocking stages still have to be resolved before the
# run is complete; they just don't hold a later stage hostage.
FAMILIES = {
    "software": ("/forge", "FORGE-STATE.md", [
        ("G",  "GTM & founder-resource fit",   False),
        ("H",  "Hunt + tournament",            False),
        ("0",  "Capture + kill criteria",      True),
        ("0A", "Intended-use intake",          True),
        ("1",  "Validate (three verdicts)",    True),
        ("S",  "Spec: grill, glossary, review", True),
        ("2",  "Build (GSD is the engine)",    True),
        ("2B", "Brand system",                 False),
        ("3",  "Synth usability to the gate",  True),
        ("4",  "Field test, real world",       True),
        ("5",  "Ship + learnings",             False),
    ]),
    "games": ("/forge-games", "FORGE-STATE.md", [
        ("G",  "GTM (skip for personal games)",     False),
        ("H",  "Hunt (rare)",                       False),
        ("0",  "Capture + FUN criteria",            True),
        ("1",  "Validate",                          True),
        ("T",  "TOOLCHAIN GATE",                    True),
        ("P",  "PROTOTYPE, find the fun",           True),
        ("S",  "SPEC the slice (light)",            True),
        ("V",  "VERTICAL SLICE (the Cerny gate)",   True),
        ("2",  "BUILD (GSD, gated behind V)",       True),
        ("3'", "PLAYTEST, real humans",             True),
        ("4",  "FIELD TEST (the real couch)",       True),
        ("5",  "SHIP + LEARNINGS",                  False),
    ]),
    "gtm": ("/forge-gtm", "LAUNCH-STATE.md", [
        ("0", "Intake (the brief)",                 True),
        ("1", "Category entry points and ICPs",     True),
        ("2", "Strategy fan-out",                   True),
        ("M", "Money step: a live way to pay",      True),
        ("3", "Copy fan-out (after Gate 2)",        True),
        ("4", "Assembly + voice pass",         True),
        ("5", "Review and ship",                    False),
        ("R", "Revenue read at 28 days",            True),
    ]),
    "research": ("/forge-research", "RESEARCH-STATE.md", [
        ("0", "Frame and question bank",            True),
        ("1", "Source map: all the SINTs",          True),
        ("2", "Evidence ledger + verification",     True),
        ("3", "Sourced personas and synth panel",   True),
        ("4", "The paper",                          True),
        ("5", "Downstream fix list and ship",       False),
    ]),
    "content": ("/forge-content", "CONTENT-STATE.md", [
        ("0", "Brief",                              True),
        ("1", "Research digest",                    True),
        ("2", "Hook and title tournament",          True),
        ("3", "Script, shot list, b-roll",          True),
        ("4", "Capture and edit",                   True),
        ("5", "Packaging and publish",              True),
        ("6", "Measure and learn (72h / 28d)",      True),
    ]),
    "offer": ("/forge-offer", "OFFER-STATE.md", [
        ("0", "Brief and the money step",           True),
        ("1", "CEP from the audience's own words",  True),
        ("2", "Offer, two-sided",                   True),
        ("3", "Build the thing",                    True),
        ("4", "Landing page and email sequence",    True),
        ("5", "Launch, money step first",           True),
        ("6", "Measure at 28 days",                 True),
    ]),
    "client": ("/forge-client", "CLIENT-STATE.md", [
        ("0", "Discovery and the money step",        True),
        ("1", "Proposal, two-sided, signed, paid",   True),
        ("2", "Shoot and edit spec, shoot, cut",     True),
        ("3", "Delivery, capped",                    True),
        ("4", "Invoice, then paid",                  True),
        ("5", "Testimonial, case study, write-back", False),
    ]),
    "ads": ("/forge-ads", "ADS-STATE.md", [
        ("0", "Intake and the measurement gate",          True),
        ("1", "Plan, kill rules written first",          True),
        ("2", "Creative and destination, two-sided",     True),
        ("3", "Launch, paused first, go recorded",       True),
        ("4", "7-day read: kill or scale by the rules",  True),
        ("5", "28-day read and write-back",              True),
    ]),
    "cfo": ("/forge-cfo", "CFO-STATE.md", [
        ("0", "Intake: client, lanes, period",            True),
        ("1", "Tax lane (cpa agent, cited memo)",         True),
        ("2", "Close lane (weekly / monthly)",            True),
        ("3", "CFO lane (forecast, margin, decisions)",   True),
        ("4", "Year-end / preparer pack",                 True),
        ("5", "Ship and write-back",                      False),
    ]),
    "job": ("/job-apply", "JOB-STATE.md", [
        ("1",  "Source the jobs",                        True),
        ("1A", "Read the form first (Check 7)",          True),
        ("2",  "Research (/job-cep)",                    True),
        ("3",  "Tailor in the applicant's voice",                 True),
        ("4",  "Synth gate, both documents, 9/10",       True),
        ("5",  "Assemble the packet",                    True),
        ("6",  "Submit on explicit go, log outcome",     True),
    ]),
}
SPEC_FAMILIES = ("software", "games")       # families with Stage S (SPEC), checked by forge_spec.py
DRIVEN_FAMILIES = SPEC_FAMILIES + ("gtm",)  # families `forge-state run` drives (forge_driver.py)
MONEY_STAGES = ("M", "R")                   # gtm stages added 2026-12-15 (the money step); opt-in for older runs
MANIFESTS = sorted({v[1] for v in FAMILIES.values()})
RESOLVED = ("pass", "waived", "n/a")          # counts as done
STATES = ("pass", "fail", "pending", "waived", "n/a")


def family(st):
    fam = (st or {}).get("family", "software")
    cmd, manifest, stages = FAMILIES.get(fam, FAMILIES["software"])
    if fam in SPEC_FAMILIES and (st or {}).get("gates") and "S" not in st["gates"]:
        # Stage S (2026-10-15) is new: a run that began before it stays as it was
        # until it opts in with `forge-state migrate --spec`.
        stages = [x for x in stages if x[0] != "S"]
    if fam == "gtm" and (st or {}).get("gates") and "M" not in st["gates"]:
        # The money step (2026-12-15) is new: a launch plan begun before it stays as it was
        # until it opts in with `forge-state migrate --money`.
        stages = [x for x in stages if x[0] not in MONEY_STAGES]
    return {
        "name": fam, "cmd": cmd, "manifest": manifest,
        "order": [s[0] for s in stages],
        "names": {s[0]: s[1] for s in stages},
        "blocking": {s[0]: s[2] for s in stages},
    }


def is_parked(st):
    return bool((st or {}).get("parked"))


def is_focus(st):
    return bool((st or {}).get("focus"))


def park_text(st):
    p = (st or {}).get("parked") or {}
    if not p:
        return ""
    since, why = p.get("since", "?"), p.get("reason", "")
    return "parked %s%s" % (since, " — " + why if why else "")


def today():
    return dt.date.today().isoformat()


def age_days(since):
    try:
        return (dt.date.today() - dt.date.fromisoformat(str(since))).days
    except Exception:
        return 0


# --------------------------------------------------------------------------
# Frontmatter. Values are JSON-encoded on the right of `key:`, which is valid
# YAML and round-trips with the stdlib alone (no PyYAML in the public repo).
# --------------------------------------------------------------------------
FM_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
TOP_KEYS = ("forge_state_version", "project", "family", "command", "mode",
            "verdict", "stage", "next_action", "updated", "parked", "focus")


def parse_frontmatter(text):
    m = FM_RE.match(text)
    if not m:
        return None, text
    st, gates = {}, {}
    in_gates = False
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and in_gates:
            k, _, v = line.strip().partition(":")
            gates[json.loads(k) if k.startswith('"') else k] = json.loads(v.strip())
            continue
        in_gates = False
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if k == "gates":
            in_gates = True
            continue
        try:
            st[k] = json.loads(v) if v else None
        except ValueError:
            st[k] = v
    st["gates"] = gates
    if "forge_state_version" not in st:      # someone else's frontmatter (title/date/status)
        return None, text
    return st, text[m.end():]


def foreign_frontmatter(text):
    """Top-level keys of a non-forge frontmatter block, so init can carry them along."""
    m = FM_RE.match(text)
    if not m:
        return {}, text
    extra = {}
    for line in m.group(1).splitlines():
        if line.startswith(" ") or not line.strip():
            continue
        k, _, v = line.partition(":")
        extra[k.strip()] = v.strip()
    return extra, text[m.end():]


def render_frontmatter(st):
    out = ["---"]
    for k in TOP_KEYS:
        out.append("%s: %s" % (k, json.dumps(st.get(k))))
    for k, v in st.items():
        if k not in TOP_KEYS and k != "gates":
            out.append("%s: %s" % (k, json.dumps(v)))
    out.append("gates:")
    for k in family(st)["order"]:
        g = st["gates"].get(k, {"state": "pending", "since": today(), "note": ""})
        out.append("  %s: %s" % (json.dumps(k), json.dumps(g)))
    out.append("---")
    return "\n".join(out) + "\n"


def manifest_path(root, st=None, fam=None):
    if fam:
        return os.path.join(root, FAMILIES[fam][1])
    if st:
        return os.path.join(root, family(st)["manifest"])
    for name in MANIFESTS:                      # tracked manifest wins
        p = os.path.join(root, name)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as fh:
                if parse_frontmatter(fh.read())[0] is not None:
                    return p
    for name in MANIFESTS:                      # then any legacy prose manifest
        p = os.path.join(root, name)
        if os.path.exists(p):
            return p
    return None


def load(root):
    """(state, body, path). state is None when untracked."""
    p = manifest_path(root)
    if not p:
        return None, "", None
    with open(p, encoding="utf-8") as fh:
        st, body = parse_frontmatter(fh.read())
    return st, body, p


def derive_stage(st):
    f = family(st)
    for k in f["order"]:
        if st["gates"].get(k, {}).get("state", "pending") not in RESOLVED:
            return k
    return "DONE"


def save(root, st, body, path, touch=True):
    st["forge_state_version"] = VERSION
    st["command"] = family(st)["cmd"]
    st["stage"] = derive_stage(st)
    if touch:                       # park / unpark / focus are bookkeeping, not work:
        st["updated"] = today()     # they must not launder an idle clock back to zero
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render_frontmatter(st))
        fh.write(body)


def blank(project, fam, mode):
    f = family({"family": fam})
    return {
        "forge_state_version": VERSION,
        "project": project,
        "family": fam,
        "command": f["cmd"],
        "mode": mode,
        "verdict": None,
        "stage": f["order"][0],
        "next_action": "Run Stage %s: %s." % (f["order"][0], f["names"][f["order"][0]]),
        "updated": today(),
        "gates": {k: {"state": "pending", "since": today(), "note": ""} for k in f["order"]},
    }


BODY_TEMPLATE = """
# {manifest_title} — {project}

**Resume-cold manifest** for the `{cmd}` run. The frontmatter above is the
machine state (`forge-state` owns it, never edit it by hand). Everything below
is for a human picking this run up with no memory of the session.

## Current position

- **Stage:** see frontmatter. `forge-state next` prints the single next action.
- **Run mode:** {mode}
- **Verdict:** pending

## Artifact checklist

| Stage | Artifact | Path | Gate |
|---|---|---|---|

## Decisions and gate overrides

(Every `waived` gate has its reason here as well as in its frontmatter note.)

## Human touchpoint

Recorded in the frontmatter `human:` list, never here by hand:
`forge-state human "<who>" --when <date> --how "<channel>" --said "<verbatim or path>"`.
`forge-state status` prints every entry; a run with none is flagged
"HUMAN: none yet, all-synthetic" (F5: flagged, not blocked).

## Graded predictions

Recorded in the frontmatter `outcomes:` list, never here by hand, at the
family's last stage (F15):
`forge-state outcome <score|ship|field|reggie> --predicted "…" --actual "…" --grade hit|partial|miss [--append <file>]`.
`forge-state status` prints the tally; a run at its last stage with none is
flagged "OUTCOMES: none graded" (flagged, not blocked). `forge-state scan
--calibration` reads them across every run, which is how a gate threshold earns
a change.

## Compute split

local / NAS / agy / Sonnet / Opus:

## Log

- {date} — run initialized (`forge-state init --family {family}`).
"""


# --------------------------------------------------------------------------
# Queries
# --------------------------------------------------------------------------
def owed(st):
    """Blocking stages not resolved, in order: (stage, gate)."""
    f = family(st)
    return [(k, st["gates"].get(k, {})) for k in f["order"]
            if f["blocking"][k] and st["gates"].get(k, {}).get("state", "pending") not in RESOLVED]


def failed(st):
    return [(k, g) for k, g in st["gates"].items() if g.get("state") == "fail"]


def pending_any(st):
    f = family(st)
    return [(k, st["gates"].get(k, {})) for k in f["order"]
            if st["gates"].get(k, {}).get("state", "pending") not in RESOLVED]


def paste_block(root, st, stage):
    f = family(st)
    home = os.path.expanduser("~")
    shown = "~" + root[len(home):] if root.startswith(home) else root
    ending = "a DON'T BUILD" if f["name"] in ("software", "games") else "a verdict that ends the run"
    return ("\n▶ CLEAR, THEN PASTE:\n\n"
            "  cd %s && %s\n"
            "  Resume at Stage %s. Do not stop at stage boundaries; STOP means only a\n"
            "  human-only input, an irreversible/outward action, or %s.\n"
            % (shown, f["cmd"], stage, ending))


def humans(st):
    """The named real-human touchpoints (F5). A list; a run can have several."""
    h = st.get("human")
    return h if isinstance(h, list) else []


def human_lines(st):
    """status lines for the human field: one per entry, or the F5 flag."""
    hs = humans(st)
    if not hs:
        return ["  ⚠️  HUMAN: none yet, all-synthetic  ← F5: flagged, not blocked. "
                "Record one: forge-state human \"<who>\" --how \"<channel>\" --said \"…\""]
    out = []
    for h in hs:
        said = h.get("said", "")
        if len(said) > 90:
            said = said[:87] + "…"
        out.append("  🧑  HUMAN: %s · %s · %s%s" % (
            h.get("when", "?"), h.get("who", "?"), h.get("how", "?"),
            "  (stage %s)" % h["stage"] if h.get("stage") else ""))
        if said:
            out.append("        \u201c%s\u201d" % said)
    return out


def past_stage_one(st):
    """True once the family's Stage 1 gate is resolved (pass/waived/n/a)."""
    return st["gates"].get("1", {}).get("state", "pending") in RESOLVED


# --------------------------------------------------------------------------
# Outcomes (F15): a prediction graded against what actually happened. Reggie
# writes one at every stage and the gates score every artifact; nobody graded
# either until this existed. A list in the frontmatter, like `human`.
# --------------------------------------------------------------------------
GRADES = ("hit", "partial", "miss")
OUTCOME_KINDS = ("score", "ship", "field", "reggie")   # the vocabulary; free text is allowed


def outcomes(st):
    o = st.get("outcomes")
    return o if isinstance(o, list) else []


def last_stage(st):
    return family(st)["order"][-1]


def at_last_stage(st):
    """True once every stage before the family's last one is resolved: the run is closing."""
    return derive_stage(st) in (last_stage(st), "DONE")


def outcome_text(o):
    return "%s · %s · stage %s · predicted %s → actual %s%s" % (
        str(o.get("grade", "?")).upper(), o.get("what", "?"), o.get("stage", "?"),
        o.get("predicted", "?"), o.get("actual", "?"),
        "  (%s)" % o["note"] if o.get("note") else "")


def outcome_tally(os_):
    return {g: sum(1 for o in os_ if o.get("grade") == g) for g in GRADES}


def outcome_lines(st):
    """status lines for the outcomes field: a tally and one line per entry, or the F15 flag."""
    os_ = outcomes(st)
    if not os_:
        if at_last_stage(st):
            return ["  ⚠️  OUTCOMES: none graded  ← F15: flagged, not blocked. Grade one: "
                    "forge-state outcome score --predicted \"…\" --actual \"…\" --grade hit|partial|miss"]
        return []
    t = outcome_tally(os_)
    out = ["  🎯  OUTCOMES: %d hit · %d partial · %d miss" % (t["hit"], t["partial"], t["miss"])]
    for o in os_:
        out.append("        %s" % outcome_text(o))
    return out


def cmd_outcome(root, st, body, path, args):
    f = family(st)
    if args.stage and args.stage not in st["gates"]:
        sys.exit("unknown stage %r for %s (expected one of %s)"
                 % (args.stage, f["cmd"], ", ".join(f["order"])))
    if not args.predicted.strip() or not args.actual.strip():
        sys.exit("--predicted and --actual are the record. Empty is not an outcome; "
                 "if nothing was predicted there is nothing to grade.")
    entry = {"what": args.what, "predicted": args.predicted.strip(), "actual": args.actual.strip(),
             "grade": args.grade, "when": args.when or today()}
    if args.stage:
        entry["stage"] = args.stage
    else:
        cur = derive_stage(st)
        entry["stage"] = last_stage(st) if cur == "DONE" else cur
    if args.note:
        entry["note"] = args.note
    os_ = outcomes(st)
    os_.append(entry)
    st["outcomes"] = os_
    save(root, st, body, path)
    print("outcome %d graded: %s" % (len(os_), outcome_text(entry)))

    # The ruling goes where the prediction lives: Reggie's ledger by default,
    # a panel's learnings file when asked. One line, appended, never rewritten.
    dest = args.append
    if not dest and args.what == "reggie":
        cand = os.path.join(root, ".reggie", "predictions.md")
        if os.path.exists(cand):
            dest = cand
    if dest:
        dest = dest if os.path.isabs(dest) else os.path.join(root, dest)
        line = "- %s | %s | %s | %s | stage %s | predicted: %s | actual: %s%s\n" % (
            entry["when"], st.get("project", os.path.basename(root)), entry["what"],
            entry["grade"].upper(), entry["stage"], entry["predicted"], entry["actual"],
            " | " + entry["note"] if entry.get("note") else "")
        with open(dest, "a", encoding="utf-8") as fh:
            fh.write(line)
        home = os.path.expanduser("~")
        print("appended to %s" % ("~" + dest[len(home):] if dest.startswith(home) else dest))
    return 0


def cmd_human(root, st, body, path, args):
    f = family(st)
    if args.stage and args.stage not in st["gates"]:
        sys.exit("unknown stage %r for %s (expected one of %s)"
                 % (args.stage, f["cmd"], ", ".join(f["order"])))
    if not args.said.strip():
        sys.exit("--said is the record: the verbatim, or the path to it. Empty is not a touchpoint.")
    entry = {"who": args.who, "when": args.when or today(), "how": args.how, "said": args.said}
    if getattr(args, "kind", None):
        entry["kind"] = args.kind               # fix | feature: the 90% score after hand-off
    if getattr(args, "passes", False):
        entry["passes"] = True                  # these words clear the human gate at this stage
    if args.stage:
        entry["stage"] = args.stage
    else:
        cur = derive_stage(st)
        if cur != "DONE":
            entry["stage"] = cur
    hs = humans(st)
    hs.append(entry)
    st["human"] = hs
    save(root, st, body, path)
    print("human touchpoint %d recorded: %s · %s · %s" % (len(hs), entry["when"], entry["who"], entry["how"]))
    return 0


def cmd_status(root, st, body, path, args):
    f = family(st)
    print("%s  [%s · %s mode]" % (st["project"], f["cmd"], st.get("mode", "?")))
    if is_parked(st):
        print("PARKED   %s  (scan will not print it; forge-state unpark to bring it back)"
              % park_text(st))
    if is_focus(st) and not is_parked(st):
        print("FOCUS    pinned to the WIP %d — scan prints this one first" % WIP_CAP)
    if st.get("verdict"):
        print("verdict: %s" % st["verdict"])
    stage = derive_stage(st)
    print("stage:   %s%s" % (stage, " — " + f["names"][stage] if stage in f["names"] else ""))
    print("updated: %s (%d days ago)\n" % (st.get("updated", "?"), age_days(st.get("updated"))))
    for k in f["order"]:
        g = st["gates"].get(k, {})
        state = g.get("state", "pending")
        mark = {"pass": "✅", "waived": "⏭", "n/a": "—", "fail": "❌"}.get(state, "⬜")
        flag = ""
        if state == "fail":
            flag = "  ← FAILED: needs a decision"
        elif f["blocking"][k] and state not in RESOLVED:
            d = age_days(g.get("since", today()))
            flag = "  ← BLOCKING%s" % (", owed %d days" % d if d else "")
        print("  %s  %-3s %-36s %-8s%s" % (mark, k, f["names"][k], state, flag))
        if g.get("note"):
            print("        %s" % g["note"])
    print()
    for line in human_lines(st):
        print(line)
    for line in outcome_lines(st):
        print(line)
    if f["name"] in DRIVEN_FAMILIES:
        import forge_driver
        for line in forge_driver.handoff_lines(st) + forge_driver.ask_lines(st):
            print(line)
    o, fl = owed(st), failed(st)
    print("\n%d blocking gate%s outstanding%s." % (
        len(o), "" if len(o) == 1 else "s", ", %d FAILED" % len(fl) if fl else ""))
    print("next action: %s" % st.get("next_action", "—"))
    return 0


def cmd_next(root, st, body, path, args):
    f = family(st)
    fl = failed(st)
    if fl:
        k, g = fl[0]
        print("STOP — Stage %s (%s) FAILED." % (k, f["names"][k]))
        if g.get("note"):
            print("Note: %s" % g["note"])
        print("\nThis is one of the three real stops: it needs a decision, not more work.")
        print("  fix and re-run:   forge-state gate %s pending --note \"…\"" % json.dumps(k))
        print("  waive (recorded): forge-state gate %s waived --note \"why\"" % json.dumps(k))
        print("  end the run:      forge-state verdict \"DON'T BUILD: …\"")
        return 3
    p = pending_any(st)
    if p:
        k, g = p[0]
        blocking = f["blocking"][k]
        d = age_days(g.get("since", today()))
        print("NEXT%s: Stage %s — %s%s" % (
            " OWED" if blocking else "", k, f["names"][k],
            "  (owed %d day%s)" % (d, "" if d == 1 else "s") if d else ""))
        if not blocking:
            print("(non-blocking: do it, or `forge-state gate %s n/a --note \"why\"` if it does not apply)"
                  % json.dumps(k))
        if g.get("note"):
            print("Note: %s" % g["note"])
        if k == "S" and f["name"] in SPEC_FAMILIES:
            print("Needs: SPEC.md + GLOSSARY.md + SPEC-REVIEW.md at the run root (grill the frontier, spec, "
                  "2-3 fresh reviewers, every finding ruled). Pass is checked: forge-state gate S pass")
        print("Project next action: %s" % st.get("next_action", "—"))
        print(paste_block(root, st, k))
        return 2 if owed(st) else 0
    print("RUN COMPLETE — every stage resolved. Verdict: %s" % (st.get("verdict") or "(none recorded)"))
    print("Write the learnings back (the skill's LEARNINGS.md) if not done.")
    if not outcomes(st):
        print("No prediction graded (F15): forge-state outcome score|ship|field|reggie "
              "--predicted \"…\" --actual \"…\" --grade hit|partial|miss")
    return 0


def founder_words(s):
    """Words in an --founder-said override; 3+ means the founder actually said something."""
    return len(re.findall(r"[^\W_]+", s or ""))


def cmd_gate(root, st, body, path, args):
    f = family(st)
    k = args.stage
    if k not in st["gates"]:
        sys.exit("unknown stage %r for %s (expected one of %s)"
                 % (k, f["cmd"], ", ".join(f["order"])))
    if args.state == "waived" and not args.note:
        sys.exit("a waived gate is an override; record why: --note \"…\"")
    said = (getattr(args, "founder_said", "") or "").strip()
    if f["blocking"][k] and founder_words(said) < 3 and not (k in ("2H", "S") and args.state == "n/a"):
        # forge 1.11 (90% MVP, 2026-10-18): the audit found Stage 3 forced or waived on
        # several projects. A blocking gate is skipped only in the founder's words.
        if args.force:
            sys.exit("refused: a bare --force no longer passes a blocking gate. Out of order is the founder's call: "
                     "add --founder-said \"<their words, 3+>\"")
        if args.state in ("waived", "n/a"):
            sys.exit("refused: Stage %s is blocking; %s is the founder's call alone. Record their words: "
                     "forge-state gate %s %s --note \"…\" --founder-said \"<what they said>\"" % (k, args.state, k, args.state))
    if args.state in RESOLVED and not args.force:
        earlier = [e for e in f["order"][:f["order"].index(k)]
                   if f["blocking"][e] and st["gates"].get(e, {}).get("state", "pending") not in RESOLVED]
        if earlier:
            sys.exit("refused: Stage %s cannot pass while earlier blocking stage%s %s "
                     "%s unresolved. Resolve %s first (pass / waived --note / n/a), or --force "
                     "to record an out-of-order pass."
                     % (k, "" if len(earlier) == 1 else "s", ", ".join(earlier),
                        "is" if len(earlier) == 1 else "are", "it" if len(earlier) == 1 else "them"))
    if f["name"] in SPEC_FAMILIES and k == "S":
        spec_gate(root, st, f, args)
    checked = f["name"] in SPEC_FAMILIES or (f["name"] == "gtm" and k in MONEY_STAGES)
    if checked and args.state == "pass" and founder_words(said) < 3:
        # forge 1.11 (A2): a hand-called pass is refused unless the stage's artifacts verify right
        # now (forge_driver.stage_errors). `forge-state run` records passes the same way.
        import forge_driver
        errs = forge_driver.stage_errors(root, st, k, body)
        if errs:
            sys.exit("refused: Stage %s does not verify on disk (forge_driver.stage_errors):\n  - " % k
                     + "\n  - ".join(errs)
                     + "\nProduce the artifacts (forge-state run does this), or the founder overrides: "
                       "--founder-said \"<their words>\"")
    prev = st["gates"][k].get("state")
    note = args.note or ""
    if said:
        note = '[FOUNDER OVERRIDE] "%s"%s' % (said, " — " + note if note else "")
    if args.force and args.state in RESOLVED:
        note = "[out of order] " + note
    st["gates"][k] = {"state": args.state, "since": today(), "note": note}
    if args.next:
        st["next_action"] = args.next
    unparked = is_parked(st)
    if unparked:
        st["parked"] = None
    save(root, st, body, path)
    print("Stage %s: %s -> %s" % (k, prev, args.state))
    if unparked:
        print("(unparked: a gate moved, so this run is live again and scan can print it)")
    if args.state == "fail":
        print("A failed gate is a STOP. `forge-state next` now exits 3 until it is decided.")
        return 0
    print()
    cmd_next(root, st, body, path, args)   # show what is next; the write itself succeeded
    return 0


def spec_gate(root, st, f, args):
    """Stage S is checked against SPEC.md, GLOSSARY.md and SPEC-REVIEW.md on disk; a thin one is refused."""
    if args.state == "n/a":
        sys.exit("refused: Stage S applies to every %s build, so it cannot be n/a. Write the spec, or the "
                 "founder skips it: forge-state gate S waived --note \"<their words>\"" % f["name"])
    if args.state != "pass":
        return
    import forge_spec
    errs = forge_spec.spec_check(root, st.get("mode", "full"), f["name"])
    if errs:
        sys.exit("refused: Stage S needs a complete spec and a ruled review (SKILL.md, Stage S):\n  - "
                 + "\n  - ".join(errs)
                 + "\n(check by hand: python3 forge_spec.py %s --mode %s; or, if the founder skips it: "
                   "forge-state gate S waived --note \"<their words>\")" % (root, st.get("mode", "full")))


def cmd_migrate(root, st, body, path, args):
    """Opt a run begun before Stage S into it (S added as pending, in table order). Never touches other gates."""
    fam = st.get("family", "software")
    if getattr(args, "money", False):
        return migrate_money(root, st, body, path)
    if not getattr(args, "spec", False):
        sys.exit("migrate what? --spec adds Stage S (SPEC) to a software or games run begun before it existed; "
                 "--money adds the money step (M) and the 28-day read (R) to a gtm run begun before them")
    if fam not in SPEC_FAMILIES:
        sys.exit("Stage S belongs to the %s families; this run is %s" % (" and ".join(SPEC_FAMILIES), fam))
    if "S" in st["gates"]:
        print("nothing to migrate: this run already has Stage S")
        return 0
    order = [x[0] for x in FAMILIES[fam][2]]
    gates = {}
    for k in order:
        if k == "S":
            gates[k] = {"state": "pending", "since": today(), "note": "opted in by forge-state migrate --spec"}
        elif k in st["gates"]:
            gates[k] = st["gates"][k]
    for k, g in st["gates"].items():             # keys the family no longer lists stay where they were
        gates.setdefault(k, g)
    st["gates"] = gates
    save(root, st, body, path)
    print("migrated: added Stage S as pending (spec + spec review, before the build)")
    return 0


def migrate_money(root, st, body, path):
    """Opt a gtm run begun before the money step into it: M and R added as pending, in table order."""
    if st.get("family") != "gtm":
        sys.exit("the money step belongs to the gtm family; this run is %s" % st.get("family", "software"))
    if "M" in st["gates"]:
        print("nothing to migrate: this run already has the money step")
        return 0
    gates = {}
    for k in [x[0] for x in FAMILIES["gtm"][2]]:
        if k in MONEY_STAGES:
            gates[k] = {"state": "pending", "since": today(), "note": "opted in by forge-state migrate --money"}
        elif k in st["gates"]:
            gates[k] = st["gates"][k]
    for k, g in st["gates"].items():
        gates.setdefault(k, g)
    st["gates"] = gates
    save(root, st, body, path)
    print("migrated: added Stage M (a live way to pay) and Stage R (the 28-day revenue read) as pending")
    return 0


def cmd_park(root, st, body, path, args):
    st["parked"] = {"since": today(), "reason": args.reason or ""}
    st["focus"] = None
    save(root, st, body, path, touch=False)
    print("PARKED %s: %s" % (st["project"], args.reason or "no reason given"))
    print("It will not print in scan. forge-state unpark brings it back; so does recording a gate.")
    return 0


def cmd_unpark(root, st, body, path, args):
    if not is_parked(st):
        print("%s is not parked." % st["project"])
        return 0
    was = park_text(st)
    st["parked"] = None
    save(root, st, body, path, touch=False)
    print("unparked %s (was %s)" % (st["project"], was))
    print("next action: %s" % st.get("next_action", "—"))
    return 0


def cmd_focus(root, st, body, path, args):
    if args.off:
        st["focus"] = None
        save(root, st, body, path, touch=False)
        print("%s is no longer pinned." % st["project"])
        return 0
    st["focus"] = today()
    st["parked"] = None
    save(root, st, body, path, touch=False)
    print("FOCUS %s — pinned to the WIP %d; scan prints it first." % (st["project"], WIP_CAP))
    print("Keep the count at %d. `forge-state scan --all` shows who else claims a slot." % WIP_CAP)
    return 0


def cmd_handoff(root, st, body, path, args):
    """The first time the founder (or the ICP) gets the build for its real job. Later `human --fix`
    entries count fix rounds against it: 0-1 small rounds is the 90% bar."""
    if st.get("handoff"):
        print("hand-off already recorded: %s" % st["handoff"].get("date"))
        return 0
    st["handoff"] = {"date": args.date or today(), "stage": derive_stage(st)}
    save(root, st, body, path)
    print("hand-off recorded: %s. Tag every later ask: forge-state human founder --fix|--feature ..." % st["handoff"]["date"])
    return 0


def cmd_set_next(root, st, body, path, args):
    st["next_action"] = args.text
    save(root, st, body, path)
    print("next action: %s" % args.text)
    return 0


def cmd_verdict(root, st, body, path, args):
    st["verdict"] = args.text
    if args.close:
        for k, g in st["gates"].items():
            if g.get("state", "pending") not in RESOLVED:
                st["gates"][k] = {"state": "n/a", "since": today(),
                                  "note": "run ended: %s" % args.text}
        st["next_action"] = "Run ended (%s). Write back learnings." % args.text
    save(root, st, body, path)
    print("verdict: %s%s" % (args.text, "  (remaining stages marked n/a)" if args.close else ""))
    if args.close and not outcomes(st):
        print("No prediction graded (F15): a closed run with nothing scored teaches the gates nothing. "
              "forge-state outcome … before you leave.")
    return 0


def cmd_init(root, st, body, path, args):
    if st:
        sys.exit("%s is already tracked (frontmatter present)" % path)
    fam = args.family
    mp = manifest_path(root, fam=fam)
    project = os.path.basename(root)
    new = blank(project, fam, args.mode)

    # v1 sidecar: fold it in, then remove it. One run, one file.
    legacy = os.path.join(root, LEGACY_JSON)
    folded = False
    if os.path.exists(legacy):
        with open(legacy, encoding="utf-8") as fh:
            old = json.load(fh)
        for key in ("mode", "verdict", "next_action"):
            if old.get(key):
                new[key] = old[key]
        for k, g in old.get("gates", {}).items():
            if k in new["gates"]:
                new["gates"][k] = {"state": g.get("state", "pending"),
                                   "since": g.get("since", today()), "note": g.get("note", "")}
        folded = True

    if os.path.exists(mp):                      # existing prose manifest: prepend
        with open(mp, encoding="utf-8") as fh:
            existing = fh.read()
        extra, existing = foreign_frontmatter(existing)
        for k, v in extra.items():
            new.setdefault(k, v)
        body_out = "\n" + existing if not existing.startswith("\n") else existing
    else:
        body_out = BODY_TEMPLATE.format(
            manifest_title=os.path.splitext(os.path.basename(mp))[0], project=project,
            cmd=new["command"], mode=new["mode"], family=fam, date=today())
    save(root, new, body_out, mp)
    if folded:
        os.remove(legacy)
    print("tracked: %s  [%s, %s mode]%s" % (mp, new["command"], new["mode"],
                                            "  (folded and removed %s)" % LEGACY_JSON if folded else ""))
    return 0


# --------------------------------------------------------------------------
# scan: the session-start line. Quiet unless something has actually stalled.
# --------------------------------------------------------------------------
PRUNE = {"node_modules", "Library", "Applications", "Music", "Pictures", "Movies",
         "venv", ".venv", "__pycache__", "dist", "build", "brain",   # ~/brain mirrors ~
         "skills-archive"}


def find_manifests(home, maxdepth=5):
    hits = []
    for root, dirs, files in os.walk(home):
        depth = root[len(home):].count(os.sep)
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in PRUNE]
        if depth >= maxdepth:
            dirs[:] = []
        for f in files:
            if f in MANIFESTS:
                hits.append(os.path.join(root, f))
    return sorted(hits)


def stalled_runs(home, days):
    """Factored out of cmd_scan so the watchdog (forge_watchdog.py) can reuse the
    exact same walk instead of re-deriving stalled/failed/idle logic a second way.
    Returns (stalled, active, legacy, synthetic, ungraded, graded, parked) — the
    same seven lists cmd_scan built inline before this refactor. This is a pure
    extraction: scan's printed output must be byte-identical before and after."""
    stalled, active, legacy, synthetic, ungraded, graded, parked = [], [], [], [], [], [], []
    for mp in find_manifests(home):
        d = os.path.dirname(mp)
        s, _, _ = load(d)
        rel = "~" + d[len(home):]
        if not s:
            legacy.append(rel)
            continue
        f = family(s)
        fl, o = failed(s), owed(s)
        idle = age_days(s.get("updated"))
        if past_stage_one(s) and not humans(s):
            synthetic.append(rel)
        if at_last_stage(s) and not outcomes(s):
            ungraded.append(rel)
        for oc in outcomes(s):
            graded.append((f["name"], s.get("project", os.path.basename(d)), oc))
        if is_parked(s):
            parked.append("%s (%s)" % (rel, park_text(s)))
            continue                       # a parked run never nags; that is the whole point
        if fl:
            k = fl[0][0]
            line = ("FORGE: %s — Stage %s (%s) FAILED, decision owed → cd %s && forge-state next"
                    % (os.path.basename(d), k, f["names"][k], rel))
            stalled.append({"dir": d, "rel": rel, "line": line, "idle": idle,
                            "failed": True, "focus": is_focus(s)})
        elif o and idle >= days:
            k = o[0][0]
            line = ("FORGE: %s — Stage %s (%s) owed, idle %d day%s → cd %s && forge-state next"
                    % (os.path.basename(d), k, f["names"][k], idle, "" if idle == 1 else "s", rel))
            stalled.append({"dir": d, "rel": rel, "line": line, "idle": idle,
                            "failed": False, "focus": is_focus(s)})
        elif o:
            active.append("%s: Stage %s owed, touched today" % (rel, o[0][0]))
        else:
            active.append("%s: nothing blocking (stage %s)" % (rel, derive_stage(s)))
    return stalled, active, legacy, synthetic, ungraded, graded, parked


def cmd_scan(root, st, body, path, args):
    """The session-start line. Quiet unless something has actually stalled, and never
    more than `--cap` lines of it — see THE WIP CAP in the module docstring."""
    home = os.path.expanduser("~")
    stalled, active, legacy, synthetic, ungraded, graded, parked = stalled_runs(home, args.days)
    if args.calibration:
        return print_calibration(graded)

    # focused first, then a FAILED gate (it is a decision, not a chore), then the stalest.
    stalled.sort(key=lambda e: (not e["focus"], not e["failed"], -e["idle"], e["rel"]))
    cap = len(stalled) if (args.all or args.cap <= 0) else args.cap
    shown, hidden = stalled[:cap], stalled[cap:]

    if args.park_overflow:
        if not hidden:
            print("FORGE: nothing past the WIP cap of %d — nothing to park." % args.cap)
            return 0
        for e in hidden:
            s2, b2, p2 = load(e["dir"])
            s2["parked"] = {"since": today(),
                            "reason": "over the WIP cap of %d on %s" % (args.cap, today())}
            s2["focus"] = None
            save(e["dir"], s2, b2, p2, touch=False)
            print("PARKED %s" % e["rel"])
        print("FORGE: %d run%s parked, %d still in flight. "
              "`forge-state -C <dir> unpark` brings one back."
              % (len(hidden), "" if len(hidden) == 1 else "s", len(shown)))
        return 0

    for e in shown:
        print(e["line"] + ("   [FOCUS]" if e["focus"] else ""))

    bits = []
    if hidden:
        bits.append("%d more run%s owed a gate, not shown (WIP cap %d)"
                    % (len(hidden), "" if len(hidden) == 1 else "s", args.cap))
    if parked and (shown or hidden or args.verbose):
        bits.append("%d parked" % len(parked))
    if bits:
        how = ("`forge-state scan --park-overflow` parks every one of them"
               if hidden else "`forge-state -C <dir> unpark` brings one back")
        print("FORGE: %s — `forge-state scan --all` lists them; %s."
              % ("; ".join(bits), how))
    n_focus = sum(1 for e in stalled if e["focus"])
    if n_focus > args.cap:
        print("FORGE: %d runs are pinned FOCUS but the cap is %d. Pick. "
              "`forge-state -C <dir> focus --off`" % (n_focus, args.cap))

    if args.all:
        for a in active:
            print("ok     %s" % a)
        for p in parked:
            print("parked %s" % p)
        for l in legacy:
            print("legacy %s (prose only; track it: cd %s && forge-state init --family …)" % (l, l))
    elif not stalled and args.verbose:
        print("FORGE: nothing stalled (%d tracked, %d parked, %d legacy)"
              % (len(active) + len(stalled), len(parked), len(legacy)))
    if args.verbose and synthetic:
        print("FORGE: %d run%s past Stage 1 with no human touchpoint (F5, all-synthetic): %s"
              % (len(synthetic), "" if len(synthetic) == 1 else "s", ", ".join(synthetic)))
    if args.verbose and ungraded:
        print("FORGE: %d run%s at the last stage with no prediction graded (F15): %s"
              % (len(ungraded), "" if len(ungraded) == 1 else "s", ", ".join(ungraded)))
    return 2 if stalled else 0


def print_calibration(graded):
    """Every graded prediction on the machine, tallied by family and kind. This is
    the read that moves a gate threshold (F8): a kind that misses the same way
    three runs running is a gate set wrong, not three unlucky runs."""
    if not graded:
        print("FORGE calibration: no graded predictions yet. "
              "forge-state outcome … at the last stage of a run writes the first one.")
        return 0
    rows = {}
    for fam, proj, oc in graded:
        rows.setdefault((fam, oc.get("what", "?")), []).append((proj, oc))
    runs = len({p for _, p, _ in graded})
    print("FORGE calibration: %d graded prediction%s across %d run%s"
          % (len(graded), "" if len(graded) == 1 else "s", runs, "" if runs == 1 else "s"))
    print("  %-10s %-10s %4s %8s %5s %4s" % ("family", "what", "hit", "partial", "miss", "n"))
    for (fam, what), items in sorted(rows.items()):
        t = outcome_tally([oc for _, oc in items])
        print("  %-10s %-10s %4d %8d %5d %4d" % (fam, what, t["hit"], t["partial"], t["miss"], len(items)))
    misses = [(p, oc) for _, p, oc in graded if oc.get("grade") != "hit"]
    if misses:
        print("  not a hit:")
        for p, oc in misses:
            print("    %s: %s" % (p, outcome_text(oc)))
    return 0


def main():
    ap = argparse.ArgumentParser(prog="forge-state", description=__doc__.split("\n\n")[0])
    ap.add_argument("-C", dest="root", default=".", help="run directory (where the manifest lives)")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("status", help="every gate, what blocks, how long owed")
    sub.add_parser("next", help="the single next action; exit 2 = blocking gate owed, 3 = a gate FAILED")
    g = sub.add_parser("gate", help="record a stage transition")
    g.add_argument("stage")
    g.add_argument("state", choices=STATES)
    g.add_argument("--note", default="")
    g.add_argument("--next", default="", help="set the project's next action in the same write")
    g.add_argument("--founder-said", dest="founder_said", default="",
                   help="the only override on a blocking gate: the founder's words, verbatim (3+), for waived / "
                        "n/a / --force / a pass whose artifacts don't verify")
    g.add_argument("--force", action="store_true", help="allow an out-of-order pass (recorded as such)")
    h = sub.add_parser("human", help="record the named real-human touchpoint (F5); a run can have several")
    h.add_argument("who", help="the person, by name or role (the client, a viewer)")
    h.add_argument("--when", default="", help="YYYY-MM-DD (default: today)")
    h.add_argument("--how", required=True, help="the channel: in person, phone, text, email, recording")
    h.add_argument("--said", required=True, help="the verbatim, or the path to it")
    h.add_argument("--stage", default="", help="which stage the read belongs to (default: current)")
    hk = h.add_mutually_exclusive_group()
    hk.add_argument("--fix", dest="kind", action="store_const", const="fix",
                    help="after hand-off: something broken or missing that the ICP needs (counts against 90%%)")
    hk.add_argument("--feature", dest="kind", action="store_const", const="feature",
                    help="after hand-off: an addition or refinement (fine)")
    h.add_argument("--passes", action="store_true",
                   help="these words clear the human gate at --stage (a verdict, not a bug report or an ask)")
    rn = sub.add_parser("run", help="THE DRIVER: reconcile, run each owed stage, verify, record; stop at a human gate")
    rn.add_argument("--until", default=None, help="stop once this gate passes")
    rn.add_argument("--dry-run", dest="dry_run", action="store_true", help="print the plan; change nothing")
    rn.add_argument("--max-steps", dest="max_steps", type=int, default=40)
    sl = sub.add_parser("stalls", help="read-only: runs in WORKSPACE.md projects untouched 14+ days, finish-or-kill")
    sl.add_argument("--days", type=int, default=14)
    sl.add_argument("--workspace", default=None, help="path to WORKSPACE.md (default ~/WORKSPACE.md)")
    ho = sub.add_parser("handoff", help="record the first hand-off (the driver does this at Stage 4)")
    ho.add_argument("--date", default="", help="YYYY-MM-DD (default: today)")
    oc = sub.add_parser("outcome", help="grade a prediction against its actual (F15); a run records several")
    oc.add_argument("what", help="what was predicted: score | ship | field | reggie (or any short label)")
    oc.add_argument("--predicted", required=True, help="the prediction, as written at the time")
    oc.add_argument("--actual", required=True, help="what actually happened")
    oc.add_argument("--grade", required=True, choices=GRADES)
    oc.add_argument("--stage", default="", help="the stage the prediction was MADE at (default: current)")
    oc.add_argument("--when", default="", help="YYYY-MM-DD (default: today)")
    oc.add_argument("--note", default="", help="one line: why it missed, or what it teaches the gate")
    oc.add_argument("--append", default="", help="also append one line to this file "
                    "(a panel's learnings file; `reggie` defaults to .reggie/predictions.md)")
    pk = sub.add_parser("park", help="stop this run nagging: scan will not print it")
    pk.add_argument("reason", nargs="?", default="", help="one line: why it is parked, not dead")
    sub.add_parser("unpark", help="bring a parked run back into scan")
    fo = sub.add_parser("focus", help="pin this run to the top of the capped scan list")
    fo.add_argument("--off", action="store_true", help="unpin it")
    n = sub.add_parser("set-next", help="set the single next action")
    n.add_argument("text")
    v = sub.add_parser("verdict", help="record the verdict")
    v.add_argument("text")
    v.add_argument("--close", action="store_true", help="the verdict ends the run: mark remaining stages n/a")
    mg = sub.add_parser("migrate", help="opt a run begun before a newer stage into it; never touches existing gates")
    mg.add_argument("--spec", action="store_true",
                    help="software or games runs begun before Stage S: add S as pending")
    mg.add_argument("--money", action="store_true",
                    help="gtm runs begun before the money step: add M and R as pending")
    i = sub.add_parser("init", help="track this run (new manifest, or frontmatter onto an existing one)")
    i.add_argument("--family", default="software", choices=sorted(FAMILIES) + ["yt"])
    i.add_argument("--mode", default="full", help="full | speed-run | autonomous")
    sc = sub.add_parser("scan", help="every run idle with a gate owed (session-start hook)")
    sc.add_argument("--all", action="store_true", help="also list active and legacy runs")
    sc.add_argument("--days", type=int, default=1, help="idle days before a run counts as stalled")
    sc.add_argument("--verbose", action="store_true", help="print a line even when nothing stalled")
    sc.add_argument("--calibration", action="store_true",
                    help="tally every graded prediction across every run, by family and kind")
    sc.add_argument("--cap", type=int, default=WIP_CAP,
                    help="most stalled runs to print; the rest become one counted line (0 = no cap)")
    sc.add_argument("--park-overflow", dest="park_overflow", action="store_true",
                    help="park every stalled run past the cap, in one move")
    import forge_watchdog
    forge_watchdog.add_subparser(sub)
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    cmd = args.cmd or "status"
    st, body, path = (None, "", None) if cmd in ("scan", "watchdog", "stalls") else load(root)

    if cmd == "stalls":
        import forge_driver
        return forge_driver.cmd_stalls(args)
    if cmd == "scan":
        return cmd_scan(root, None, None, None, args)
    if cmd == "watchdog":
        return forge_watchdog.cmd_watchdog(args)
    if cmd == "init":
        if args.family == "yt":
            sys.exit("yt was folded into gtm on 2026-09-10: use --family gtm and set "
                     "`--lens youtube` in SPEC.md")
        return cmd_init(root, st, body, path, args)
    if st is None:
        sys.exit("not a tracked Forge run: no manifest with frontmatter in %s%s\n"
                 "  track it: forge-state init --family %s"
                 % (root, " (prose-only %s found)" % os.path.basename(path) if path else "",
                    "|".join(sorted(FAMILIES))))
    if cmd == "run":
        import forge_driver
        return forge_driver.cmd_run(root, st, body, path, args)
    if cmd == "handoff":
        return cmd_handoff(root, st, body, path, args)
    return {"status": cmd_status, "next": cmd_next, "gate": cmd_gate, "human": cmd_human,
            "outcome": cmd_outcome, "set-next": cmd_set_next, "verdict": cmd_verdict,
            "park": cmd_park, "unpark": cmd_unpark, "migrate": cmd_migrate,
            "focus": cmd_focus}[cmd](root, st, body, path, args)


if __name__ == "__main__":
    sys.exit(main())
