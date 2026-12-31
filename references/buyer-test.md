# The 48-hour buyer test

Find out if strangers will pay before you spend weeks building. This follows Noah Kagan's [Million Dollar Weekend test](https://noahkagan.com/validate-a-business-idea/): **three paying customers in 48 hours.** The rest of the rules here are Forge's own.

Use it for something you plan to sell. Skip it for a tool you're making for yourself.

## 1. Pick one job

If there are finished products and you're choosing which to sell, use `choose-product.md` first. If there's no idea yet, list three problems that come up again and again, where the person has a skill that helps and can reach the people who have it. Compare them on how much it hurts, how easy buyers are to reach, what people already spend, and how much work each sale would take. Check whether a competitor already does it for free, including settings that are easy to miss. Drop the weak ones now.

## 2. Make one offer

Write `offer.md`:

- **Who** it's for, and the moment that makes them need it
- **The promise** in one sentence
- **What they get**, what they don't, and when they get it
- **What they use now**, and why this is better
- **The price.** One price, one currency
- **Refunds**, and what happens if you never build it
- **What you keep per sale** after fees, refunds, delivery and support

Take away the buyer's biggest worry instead of piling on bonuses. No fake deadlines, made-up results or promises you can't keep. If each sale loses money, stop here.

## 3. Find ten people who could buy

Write `buyers.md` with up to ten real people or businesses that fit: why they fit, a dated link showing the need, and how you're allowed to reach them. People who recently asked for this beat people who follow you. If you can only find four, that tells you something. Keep their details private.

If you can't get ten, that's a valid result. Write down how many you found, where you looked, and where you couldn't look (private groups, sites that block readers). A named community plus the owner's own list or customers can stand in for named people. Say so, and say how big each is. Never fill the list with made-up, simulated or guessed buyers. When the list is short because you couldn't look, record the evidence as incomplete and don't give a verdict stronger than "test it". A short list because you looked and found few is a finding, and it lowers the verdict.

## 4. Decide what the result means first

Write down the offer, price, start time and end time before anyone sees it. If you change the price or the promise halfway through, that's a new test.

| Real buyers after 48 hours | What to do |
|---|---|
| 0 | Stop this offer |
| 1 or 2 | Change one thing and test again |
| 3 or more | Worth a serious look. Check the payments and the costs, then decide on the build |

Three buyers is a reason to look closer. It isn't proof of a big market.

## 5. Run it

**Only the person can start this.** Before it goes live, check that a buyer can really pay, get what was promised, and get their money back. A pre-order must say plainly that it isn't finished, and when it will be.

Forge drafts the messages. The person approves who gets each one and what it says. Log each ask and each answer. If someone says no or asks you to stop, stop.

When someone has a doubt, ask one honest question to understand it. Don't argue, and don't drop the price before you know what the problem is. If someone doesn't reply, you don't know why, so don't guess.

## 6. Count honestly

A buyer counts if they're a stranger, paid full price, and haven't been refunded. Friends doing you a favor, signups, likes, "I'd totally buy that", surveys and simulated people all count as zero. If the payment page was broken, the test didn't happen. Fix it and run it again.

`buyer_test_score.py` (in the Forge folder's `scripts/`) does the counting from a small file:

```bash
python3 ~/.claude/skills/forge/scripts/buyer_test_score.py my-test.json --init   # make a blank file
python3 ~/.claude/skills/forge/scripts/buyer_test_score.py my-test.json          # score it
```

Each order looks like this. Amounts are in cents, and `source` points to the receipt:

```json
{"order_id": "1001", "offer_id": "v1", "buyer_id": "buyer-a", "status": "paid",
 "amount_minor": 500, "currency": "USD", "paid_at": "2027-01-04T17:00:00Z",
 "independent": true, "test": false, "source": "receipt 1001"}
```

It answers `UNRUN`, `INCONCLUSIVE`, `IN_PROGRESS`, `STOP_OFFER`, `RETEST` or `REVIEW_FOR_FORGE`. It never contacts anyone or takes money, and it can't approve a build.

If you stop, deal with anyone who already paid before you do anything else.
