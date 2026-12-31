# Private build experiments

Sometimes the quickest way to learn is to build a small version and use it in private. This is allowed for software that already has a strong case. It is a build test, not a market test. **A private build never counts as proof of demand.** No payment page, no presale, no public post, no outside user.

Why this shape: observed behavior beats stated interest ([Strategyzer](https://www.strategyzer.com/library/business-testing-is-your-hypothesis-really-validated)). One usable job built fast teaches a lot ([Michael Seibel, YC](https://www.ycombinator.com/library/6f-how-to-plan-an-mvp)). A written, falsifiable assumption beats a vague one ([Camuffo and others, 116 startups](https://www.insead.edu/faculty-research/publications/journal-articles/a-scientific-approach-entrepreneurial-decision)). The numbers below are Forge's own choices, not research results.

## When it's allowed

All of these, written down in `FORGE.md` before any build time is spent:

1. **A strong score.** Rate pain, spend, frequency, gap and economics from 0 to 2 each. The total is at least 9, and spend is 2. Spend means you can point to people who already pay for this kind of thing, with a dated link. Free installs, testimonials, imports and simulated answers don't count as spend.
2. **A reachable channel.** One specific place where the buyers are and the rules let you reach them. "Unknown" means hold. "Can't reach them" means don't build.
3. **No free twin.** If a free option does the same job, you need a documented reason someone would still choose yours. Otherwise don't build.
4. **A $50 scenario.** Fully loaded, in whole cents: `floor(visits x conversion) x (price - unit cost) - fixed cost` is at least 5000 over 90 days. Say where the traffic would come from. A forecast is not a sale.
5. **Bounded risk.** No sensitive data, no new spending, no hosted accounts or payments, delivery you can do alone, a rollback, and a maintenance plan that stops at a cap.
6. **A second reader.** Someone who didn't write the case reads it, names the strongest objection, the unknowns and the stop test, and rules on it. A concrete blocker (unsafe, impossible, duplicate work) means don't build. An unclear one means hold.

## The caps

Minutes are totals across sessions, not per session. Keep a running count and stop when any one runs out.

| Work | Cap |
|---|---|
| Build | 180 minutes |
| Testing | 120 minutes |
| The person's own time | 30 minutes |
| Upkeep over 90 days | 60 minutes |

New spending is zero. Count real extra compute, support and the person's time separately.

## While you build

- Work only toward the private test: spec, build, test. Stop before anything public.
- Any test that fails gets written down, fixed, and run again exactly as before. Don't move on past it.
- If the phone, a browser's file storage or another platform behavior matters to the claim, test it on the real device. A desktop check can't clear a phone claim.
- Write the stop and revision rules before launch, not after.

## What it never replaces

Before anyone outside sees it, do the full job: real buyer language (`real-language.md`), the buyer test (`buyer-test.md`), build checks including security, a real simulated audience for any public copy (never as proof), the go-to-market plan, and the person's yes to publish. Keep the private work as evidence. It isn't a market pass.

After it goes public, measure qualified visits, distinct paying strangers, refunds, support and net profit. Too few visits means "unknown", not "no".

`legacy/references/bounded-build-contract.md` is the strict version the 1.x driver enforced. `legacy/scripts/test_bounded.py` has the exact arithmetic and the negative cases.
