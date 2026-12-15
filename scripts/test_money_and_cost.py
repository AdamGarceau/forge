#!/usr/bin/env python3
"""Tests for forge 1.12 (2026-12-15 Forge review, items 1-4): the gtm money step (Stage M) and
28-day read (Stage R), the driver running gtm, the paid desktop ship checks (gate 10), and the
driver's cost controls (per-stage model and budget, half-budget fix rounds, the run spend cap).

Run:  python3 -m pytest -q test_money_and_cost.py
"""
import datetime as dt
import os
import tempfile

from test_mvp90_gates import (FOUNDER, NEW, OLD, drv, fs, fst, mvp, new_run, ok, state, w, worker_env)  # noqa: F401

TODAY = dt.date.today()
MONEY = """# Money step: Perfect Cuts
Offer: a Mac app that cuts retakes out of talking-head footage
Price: $149 one-time
Pay path: pre-order
Checkout: test mode
Target at 28 days: 20 paid pre-orders
Kill rule: under 5 paid pre-orders at 28 days changes the offer
Live since: %s
"""
READ = """# 28-day read
Read on: %s
Source: checkout dashboard export and site analytics
Visitors: 900
Signups: 40
Paid: 12
Revenue: $1788
Against target: miss
Decision: fix
Why: under target but over the kill rule.
"""


def gtm_run():
    return new_run(mode="full", family="gtm")


def test_new_gtm_run_has_the_money_stages_in_order():
    st = state(gtm_run())
    order = fst.family(st)["order"]
    assert order == ["0", "1", "2", "M", "3", "4", "5", "R"]
    assert fst.family(st)["blocking"]["M"] and fst.family(st)["blocking"]["R"]


def test_old_gtm_run_keeps_its_stages_until_it_migrates():
    root = gtm_run()
    st, body, path = fst.load(root)
    for k in ("M", "R"):
        st["gates"].pop(k)
    fst.save(root, st, body, path)
    assert "M" not in fst.family(state(root))["order"]
    assert "added Stage M" in ok(root, "migrate", "--money").stdout
    st = state(root)
    assert fst.family(st)["order"] == ["0", "1", "2", "M", "3", "4", "5", "R"]
    assert st["gates"]["M"]["state"] == "pending"
    assert "already has" in ok(root, "migrate", "--money").stdout


def test_money_step_refuses_a_thin_or_waitlist_only_plan():
    root = gtm_run()
    st = state(root)
    assert "no M-MONEY-STEP.md" in drv.money_errs(root, st)[0]
    w(root, "M-MONEY-STEP.md", "# Money\nOffer: x\nPay path: waitlist\n")
    errs = " | ".join(drv.money_errs(root, st))
    assert "Offer" in errs and "Price" in errs and "Why not pre-order" in errs and "Kill rule" in errs


def test_money_step_goes_live_only_on_founder_words():
    root = gtm_run()
    w(root, "M-MONEY-STEP.md", MONEY % "")
    errs = drv.money_errs(root, state(root))
    assert len(errs) == 1 and errs[0].startswith("HUMAN:") and "the founder's yes" in errs[0]
    w(root, "M-MONEY-STEP.md", MONEY % TODAY.isoformat())
    ok(root, "human", "founder", "--stage", "M", "--passes", "--how", "chat", "--said", "go, put it live")
    assert drv.money_errs(root, state(root)) == []


def test_hand_pass_of_the_money_step_must_verify():
    root = gtm_run()
    st = state(root)
    for k in ("0", "1", "2"):
        st["gates"][k] = {"state": "pass", "since": fst.today(), "note": "fixture"}
    fst.save(root, st, fst.load(root)[1], os.path.join(root, "LAUNCH-STATE.md"))
    r = fs(root, "gate", "M", "pass")
    assert r.returncode != 0 and "does not verify" in r.stderr


def test_28_day_read_waits_for_its_date_then_checks_the_numbers():
    root = gtm_run()
    w(root, "M-MONEY-STEP.md", MONEY % (TODAY - dt.timedelta(days=3)).isoformat())
    errs = drv.read_errs(root, state(root))
    assert errs[0].startswith("HUMAN:") and "due" in errs[0]
    w(root, "M-MONEY-STEP.md", MONEY % (TODAY - dt.timedelta(days=30)).isoformat())
    assert "no R-28-DAY-READ.md" in drv.read_errs(root, state(root))[0]
    w(root, "R-28-DAY-READ.md", READ % TODAY.isoformat())
    assert drv.read_errs(root, state(root)) == []
    w(root, "R-28-DAY-READ.md", (READ % TODAY.isoformat()).replace("Decision: fix", "Decision: maybe"))
    assert any("Decision" in e for e in drv.read_errs(root, state(root)))


def test_driver_runs_a_gtm_run_and_stops_at_the_money_step():
    root = gtm_run()
    long = "words " * 60
    env = worker_env(root, {"0": {"00-brief.md": long}, "1": {"01-cep-icp.md": long},
                            "2": {"02-strategy.md": long}, "M": {"M-MONEY-STEP.md": MONEY % ""}})
    r = fs(root, "run", env=env)
    assert r.returncode == 2, r.stdout + r.stderr          # The founder's yes puts the pay path live
    st = state(root)
    assert [st["gates"][k]["state"] for k in ("0", "1", "2")] == ["pass"] * 3
    assert st["asks"][0]["stage"] == "M" and "publishes" in st["asks"][0]["ask"]


def test_gtm_worker_is_told_the_artifact_name():
    root = gtm_run()
    st = state(root)
    p = drv.worker_prompt(root, st, "M", drv.stage_errors(root, st, "M"), 0)
    assert "M-MONEY-STEP.md" in p and "Stage M" in p and "Pay path" in p   # the section is pasted in


# ---- gate 10: paid desktop ship checks
SHIP = """# SHIP CHECKS
## Checks
| Check | Result | Evidence |
|---|---|---|
| Signing (Developer ID) | pass | codesign verify clean, proof file |
| Notarization | pass | spctl says Notarized Developer ID |
| License keys | pass | key activates and a bad key is refused |
| Clean install | pass | The founder installed it on a fresh user |
| Test checkout | pass | test purchase sent the key email |
| Updates | pass | previous build updated itself fine |
"""


def market_desktop(root, mcp=False):
    w(root, "validation/05-verdict.md", "# Verdict\nBUILD FOR MARKET\nDelivery mode: desktop app for Mac\n")
    if mcp:
        w(root, "SPEC.md", "# SPEC\nShips an MCP server so buyers drive it from their own AI.\n")


def test_ship_checks_apply_to_paid_desktop_apps_only():
    root = tempfile.mkdtemp()
    w(root, "validation/05-verdict.md", "# Verdict\nBUILD FOR SELF\nDelivery mode: desktop\n")
    assert mvp.ship_errs(root) == []
    market_desktop(root)
    assert "no SHIP-CHECKS.md" in mvp.ship_errs(root)[0]


def test_ship_checks_need_every_row_and_human_rows_are_asks():
    root = tempfile.mkdtemp()
    market_desktop(root, mcp=True)
    w(root, "SHIP-CHECKS.md", SHIP.replace("| Test checkout | pass |", "| Test checkout | todo |"))
    errs = mvp.ship_errs(root, built=0)
    assert any(e.startswith("HUMAN:") and "test checkout" in e for e in errs)
    assert any("MCP server" in e for e in errs)
    w(root, "SHIP-CHECKS.md", SHIP + "| MCP server | pass | Inspector tools/list shows all tools |\n")
    assert mvp.ship_errs(root, built=0) == []


# ---- cost
def test_stage_models_and_budgets(monkeypatch):
    for k in ("FORGE_WORKER_MODEL", "FORGE_STAGE_MODELS", "FORGE_WORKER_BUDGET"):
        monkeypatch.delenv(k, raising=False)
    assert drv.stage_model("0") == "haiku" and drv.stage_model("2") == "sonnet"
    assert drv.stage_budget("2") == 8.0 and drv.stage_budget("0") == 4.0 and drv.stage_budget("2", 1) == 4.0
    monkeypatch.setenv("FORGE_STAGE_MODELS", "2=opus")
    assert drv.stage_model("2") == "opus"
    assert drv.worker_cost('{"type":"result","total_cost_usd":1.23}\n', 8) == 1.23
    assert drv.worker_cost("not json", 8) == 8


def test_run_stops_at_the_spend_cap():
    root = new_run()
    env = worker_env(root, {})
    env["FORGE_RUN_BUDGET"] = "1"
    r = fs(root, "run", env=env)
    assert r.returncode == 4 and "SPEND CAP" in r.stdout, r.stdout + r.stderr


def test_spend_is_recorded():
    root = new_run()
    env = worker_env(root, {"0": {"validation/00-idea.md": "# Idea\nshort\n"}})
    env["FORGE_RUN_BUDGET"] = "100"
    fs(root, "run", env=env)
    assert state(root)["spend_usd"] > 0


def test_stage_text_cuts_one_section():
    p = os.path.join(tempfile.mkdtemp(), "S.md")
    w(os.path.dirname(p), "S.md", "## Stage 0 — a\nzero\n## Stage 0A — b\nzero-a\n### sub\nmore\n## Stage 1\none\n")
    assert drv.stage_text(p, "Stage 0") == "## Stage 0 — a\nzero"
    assert drv.stage_text(p, "Stage 0A").endswith("more") and "one" not in drv.stage_text(p, "Stage 0A")
