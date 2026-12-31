# From yes to working

## Write the spec

One to two pages in `SPEC.md`, in words the person would use:

- The problem, and the three to five jobs this has to do
- Decisions that are hard to change later, with who made each one
- What the person assumes it does. Ask "what would surprise you if it wasn't there?"
- Where it has to run: phone, browser, Mac, offline
- What it won't do
- Small slices, each one working from screen to storage

Look up facts yourself. Bring the person only real choices, with a recommendation. If words can't settle how something should look or feel, make a quick throwaway version and let them point.

Have a separate agent read the spec cold and answer: What's missing? What did nobody ask for? Would a non-coder know what they agreed to? Fix it or say why not. Then get the person's okay on the plan.

## Build it

- If GSD is installed, use it for the plan, build and check. If it isn't, offer it once, then work in small committed steps.
- One slice at a time. Finish it, run it, show it.
- Test the rules that would hurt if they broke: money, dates, saved data, who can see what.
- Have someone other than the author review the code. Look twice at logins, payments, private data and anything that runs with admin rights.
- Before anything goes live, say whether it's easy to undo and what it could break.
- `references/deadreckon-session-patterns.md` shows what this looks like with a founder who doesn't code.

## Try to break it

- Use every button, link and setting. A control that does nothing is a bug.
- Try it empty, full, offline, on a small phone, with large text, and with a screen reader.
- Check the content. Real names, real prices, real rules.
- Run it where it'll really live. A simulator isn't a phone.
- Scripts are in the Forge folder (`~/.claude/skills/forge/scripts/`, or `scripts/` in the repo). `synth_usability.py` finds confusing screens cheaply. Use it before a human tries it, never instead.

## Give it to a human

The person, or a real user, does the actual job with it on their own device. Write down what broke, what annoyed them and what was missing. Fix that list and have them try again. It's ready when they can do every core job without help.

For a paid Mac app, also check signing, notarization, a clean install on another Mac, a test purchase and an update. `mac_ship_check.sh` covers the signing part.

## Special cases

- **Screens in an app or dashboard:** `app-design.md` for the design standard and the task checks.
- **A PDF, template or other file you sell:** `digital-product.md` instead of code tests.
- **A game:** `games.md` and `game-feel.md`, or hand it to the `forge-games` agent.
- **A small private build to learn from, before the buyer test:** `build-experiments.md`. It never counts as proof of demand.
