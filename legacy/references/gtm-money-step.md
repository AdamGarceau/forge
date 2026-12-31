# The money step (forge-gtm Stages M and R, 2026-12-15)

**Why.** The Forge review on 2026-12-15 found no recorded sale from any Forge or Forge GTM run in the 60 days before it. GTM ended at a plan: strategy, copy, a launch doc, and nothing that took money or read whether money came. `/forge-offer` already runs "money step first" and "measure at 28 days"; gtm now does the same.

**Where it sits.** After Stage 2 (strategy picks the offer and price) and before Stage 3 (copy fan-out), so the copy is written for a pay path that exists, and money is tested before the polish. On a software run that is BUILD FOR MARKET, start the gtm run during Stage 2 of the build, not after Stage 5: the pay path can be live (as a pre-order or deposit) while the build is still going.

A run begun before 2026-12-15 opts in with `forge-state migrate --money`.

## Stage M — Money step: a live way to pay. BLOCKING.

Write `M-MONEY-STEP.md` in the run folder (next to LAUNCH-STATE.md):

```
# Money step: <product>
Offer: <what the buyer gets, in their words from Stage 1>
Price: <amount, one-time or per month>
Pay path: pre-order | deposit | live checkout | waitlist
Why not pre-order: <only for a waitlist: why money can't be taken yet, 8+ words>
Checkout: <the checkout or page, test mode until the founder says go>
Target at 28 days: <paid orders or deposits>
Kill rule: <the number at 28 days under which the offer changes or stops>
Live since: YYYY-MM-DD
```

Rules:

1. **Prefer money over names.** A pre-order or a refundable deposit beats a waitlist. A waitlist passes only with a reason.
2. **Kill rule before launch.** The target and the kill rule are written before anything is live, the same way Stage 0 writes kill criteria before research.
3. **The founder's yes puts it live.** Building the page and the checkout in test mode is worker work. Turning it live publishes a page that can take money, so the driver stops with one ask; it passes when `Live since:` is set and his words are recorded: `forge-state human founder --stage M --passes --how chat --said "<their words>"`.
4. **No secrets in the run folder.** Checkout keys live in the env file the payment tool reads; the artifact names the checkout, never a key.

## Stage R — Revenue read at 28 days. BLOCKING.

Due 28 days after `Live since:`. Before then the driver stops with the due date and runs nothing. On or after it, write `R-28-DAY-READ.md`:

```
# 28-day read: <product>
Read on: YYYY-MM-DD
Source: <the checkout's dashboard or export, and the analytics tool>
Visitors: <n>
Signups: <n>
Paid: <n orders or deposits>
Revenue: <$>
Against target: hit | miss
Decision: scale | fix | kill
Why: <one or two sentences, by the kill rule in M-MONEY-STEP.md>
```

Numbers come from the checkout and analytics, never an estimate. If only the founder can read them, the worker writes `ASK.md` for them. Then grade the prediction: `forge-state outcome ship --predicted "<target>" --actual "<paid>" --grade hit|partial|miss`.
