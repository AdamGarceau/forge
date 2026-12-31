"""Opt-in private software trial. No worker dispatch, spending or release authority."""
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

MARK = "PRIVATE BUILD EXPERIMENT"
CARD = "validation/05-bounded.json"
TITLE = "validation/05-verdict.md"
# Policy defaults, not evidence of cost. Minutes are cumulative across resumes.
LIMITS = {"build": 180, "qa": 120, "owner": 30, "maintenance90": 60}


def active(root, st):
    if st.get("family") != "software":
        return False
    verdict = Path(root) / TITLE
    if verdict.is_file():
        with verdict.open(encoding="utf-8", errors="replace") as file:
            if file.readline().strip() == "# " + MARK:
                return True
    return (os.path.lexists(Path(root) / CARD)
            or MARK in (st["gates"].get("1", {}).get("note") or "")
            or MARK in str(st.get("verdict") or "").upper())



def build_test_errors(card, review, evidence):
    """A high score shifts adoption questions to private QA, never to release."""
    errors = []
    scores = card.get("scores")
    axes = {"pain", "spend", "frequency", "gap", "economics"}
    if not (isinstance(scores, dict) and set(scores) == axes
            and all(type(v) is int and 0 <= v <= 2 for v in scores.values())
            and sum(scores.values()) >= 9 and scores["spend"] == 2):
        errors.append("HOLD: verify 9/10 and strong category spending")
    if card.get("behavior") != "paid-category" or len(evidence.split()) < 25:
        errors.append("HOLD: substantiate category spending and the original score")
    if card.get("autonomous_delivery") is not True or card.get("compute_budget_cents") != 0 or type(card.get("compute_budget_cents")) is not int:
        errors.append("HOLD: require autonomous delivery with zero additional compute spend")
    if card.get("risk") != "bounded" or card.get("sensitive_data") is not False:
        errors.append("HOLD: exclude sensitive data and bound the risk")
    if not isinstance(card.get("experiment"), str) or len(card["experiment"].split()) < 10:
        errors.append("HOLD: state a falsifiable private test and stop condition")
    # Integer cents and basis points. Never treat scenario traffic as observed demand.
    fields = ("price_cents", "unit_cost_cents", "fixed_cost_cents", "qualified_visits90", "conversion_bps")
    if not all(type(card.get(k)) is int and card[k] >= 0 for k in fields):
        errors.append("HOLD: supply integer costs and 90-day traffic scenario")
    else:
        price, cost, fixed, visits, bps = (card[k] for k in fields)
        if not 0 < bps <= 10000 or price <= cost or (visits * bps // 10000) * (price - cost) - fixed < 5000:
            errors.append("HOLD: scenario must clear $50 net in 90 days")
    if card.get("blocker") == "concrete":
        return ["DON'T BUILD: concrete review objection. See 04-private-review.md"]
    if card.get("blocker") != "none" or not review.startswith("# Private experiment reviewed\n") or len(review.split()) < 25:
        errors.append("HOLD: review concrete blockers, uncertainty and stop conditions independently")
    return errors

def check(root, st, driver):
    def read(name):
        return driver.rd(root, "validation/" + name) or ""

    if st.get("mode") not in ("full", "autonomous") or st.get("parked"):
        return ["HOLD: require full commercial intake and an unparked run"]
    if st.get("verdict") not in (None, "", MARK) or (st["gates"]["1"]["state"] == "pass" and MARK not in (st["gates"]["1"].get("note") or "")):
        return ["HOLD: preserve the existing verdict"]
    if st["gates"].get("H", {}).get("state") not in ("pass", "n/a"):
        return ["HOLD: resolve the hunt stage before a private decision"]
    if not driver.humans_at(st, "0A"):
        return ["HOLD: record owner intake for this audience before a private experiment"]
    for key in ("G", "0", "0A"):
        if st["gates"].get(key, {}).get("state") != "pass":
            return ["HOLD: complete Stage " + key]
        errors = driver.stage_errors(root, st, key)
        if errors:
            return errors
    try:
        card = json.loads((Path(root) / CARD).read_text())
        if type(card) is not dict:
            raise ValueError
    except (ValueError, OSError):
        return ["HOLD: supply a valid " + CARD]
    verdict = read("05-verdict.md")
    if verdict.strip().splitlines()[:1] != ["# " + MARK]:
        return ["HOLD: explicit private verdict required"]
    if card.get("slot") != "sole-active":
        return ["HOLD: the owner must park or close the other slot and confirm this one"]
    if card.get("free_exact") is True and card.get("switch_supported") is False:
        return ["DON'T BUILD: exact free substitute without a supported reason to choose this"]
    if card.get("risk") == "unbounded" or card.get("channel") == "unreachable":
        return ["DON'T BUILD: infeasible risk or distribution"]
    errors = []
    if card.get("channel") != "reachable":
        errors.append("HOLD: verify a reachable channel and permitted distribution method")
    if card.get("behavior") not in ("paid-category", "observed-costly-workaround"):
        errors.append("HOLD: require purchase evidence or observed costly behavior")
    for key, doc in (("source", "02-cep-external-signal.md"), ("venue", "G-gtm-roadmap.md")):
        link = card.get(key)
        if not (isinstance(link, str) and re.fullmatch(r"https://[a-zA-Z0-9.-]+/[^\s]+", link)
                and "." in urlsplit(link).netloc and link in read(doc)):
            errors.append("HOLD: cite a specific " + key + " recorded in " + doc)
    for key in ("buyer_problem", "observed_behavior", "offer", "access", "alternative",
                "reuse", "qa_test", "maintenance_plan", "rollback", "sales_test"):
        value = card.get(key)
        if not isinstance(value, str) or len(value.split()) < 5:
            errors.append("HOLD: document " + key)
    if type(card.get("free_exact")) is not bool or (card["free_exact"] and card.get("switch_supported") is not True):
        errors.append("HOLD: assess free parity and give evidence for switching")
    if card.get("delivery") == "failed" or card.get("qa") == "failed":
        errors.append("HOLD: reproduce and resolve the failed delivery or QA check")
    if card.get("risk") != "bounded" or card.get("private_only") is not True:
        errors.append("HOLD: bound delivery, privacy and support risks")
    if type(card.get("new_spend_cents")) is not int or card["new_spend_cents"] != 0:
        errors.append("HOLD: no new spend authorized")
    for key, maximum in LIMITS.items():
        cap, used = card.get(key + "_minutes"), card.get(key + "_used")
        if not (type(cap) is int and 0 < cap <= maximum and type(used) is int and 0 <= used < cap):
            errors.append("HOLD: missing, invalid or exhausted " + key + " budget")
    for doc in ("01-expert-panel.md", "02-cep-external-signal.md", "04-refutation.md", "06-gap-map.md"):
        errors += driver._exists(root, "validation/" + doc, "private evidence", 10)
    review = read("04-private-review.md")
    # Scored bounded cards use the private test rule by default. Existing
    # unscored cards retain their original independent endorsement contract.
    if card.get("build_test", "scores" in card) is True:
        errors += build_test_errors(card, review, read("00-score.md"))
    elif "build_test" in card and card["build_test"] is not False:
        errors.append("HOLD: build_test must be boolean")
    elif not review.startswith("# Private scope supported\n") or len(review.split()) < 25:
        errors.append("HOLD: independent review must resolve material objections for private scope")
    return errors + driver.mvp.mode_errs(root)


def run(root, st, driver, until, dry, out):
    """One verified transition per invocation. Never inherit an automatic worker."""
    gates = st["gates"]
    if not {"1", "S", "2"} <= gates.keys():
        out("HOLD: require a current manifest with specification and build gates")
        return 2
    if until and until not in ("1", "S", "2", "2H"):
        out("HOLD: private boundary, no release or other stages")
        return 2
    for key in ("1", "S", "2", "2H"):
        if key not in gates:
            continue
        gate = gates[key]
        if key == "1" or gate["state"] != "pass" or key == "S":
            errors = driver.stage_errors(root, st, key)
            if driver.pending_ask(root, st, key) or st.get("asks"):
                errors.append("HOLD: resolve open human request")
            if errors:
                out("\n".join(errors))
                return 2
        if gate["state"] != "pass":
            if gate["state"] != "pending":
                out("HOLD: resolve existing " + key + " state first")
                return 2
            note = MARK + " only. No market validation or release. Survey remains independent."
            out(("DRY RUN " if dry else "") + note + " Stage " + key)
            if not dry:
                driver.record(root, key, "pass", note, next_action="Private only. Check remaining caps before the next spec, build or QA step. No launch.")
            return 0
        if until == key:
            out(MARK + " only. Stage " + key + " already recorded.")
            return 0
    out("HOLD: private boundary. Return for full evidence, usability, field and launch review.")
    return 2
