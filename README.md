<div align="center">

<img src="assets/banner.png" alt="FORGE" width="720">

### The AI that builds your idea. And tells you if it's a bad one first.

**It told its own maker no. It'll do the same for you.**

*You've got an idea for an app, a website, a tool, whatever. You're not a programmer (or you are, and you're tired). Forge takes the idea and hands you back something real, tested, and worth showing people. The twist: before it builds a single thing, it checks whether you should build it at all. Sometimes the answer is no. It'll tell you. For free. To your face.*

![version](https://img.shields.io/badge/version-2.0.0-orange)
![agent](https://img.shields.io/badge/it%27s_an-agent-orange)
![verdicts](https://img.shields.io/badge/verdicts-self_%7C_market_%7C_don't-orange)
![built for](https://img.shields.io/badge/built_for-Claude_Code-black)
[![works with](https://img.shields.io/badge/works_with-GSD-orange)](https://github.com/open-gsd/gsd-core)
![license](https://img.shields.io/badge/license-MIT-black)

</div>

---

## The mess Forge cleans up

Right now, building something with AI usually goes like this:

1. You type a giant wall of text at a chatbot.
2. You cross your fingers.
3. It gives you something that's 70% right and 30% cursed.
4. You try to fix it. It breaks something else. Back to step 3. Forever.

It's slow, it's maddening, and here's the kicker: you might be grinding through all of that to build something nobody actually wanted.

**Forge knows the right order to do things in, so you don't have to.** It asks the smart questions first, does the homework, and quietly runs your idea past a fake focus group, all *before* it writes one line of code. The thrash never gets a chance to start.

You bring the idea and the gut calls. Forge brings the plan, the build, and the reality checks.

---

## It will tell you "no." On purpose. It's kind of the best part.

Every other build tool has exactly one goal: get you to build, because building is how they get paid. So they cheer. *Amazing idea! So brave! Ship it!*

Forge isn't selling you anything, so it can just be honest. Every idea walks out one of three doors:

🛠️ **Build it for yourself.** The pain is real and it's yours, but there's no crowd out there waiting to pay for it. Cool. Build it, use it, get on with your life. Don't quit your job over it.

🚀 **Test it with buyers.** There are real people, already gathered somewhere, already spending money or duct-taping a workaround. This one might actually be a business, so the next step is finding three strangers who'll pay for it.

🛑 **Don't build it.** There's a good free version and no reason to pick yours, or it's a legal headache, or the idea just doesn't hold up to a hard look. Way better to hear that now than after three lost weekends.

Two times it actually did this:

- **We pointed Forge at Forge.** Before we released it, we ran the tool on itself. It came back with "build it for yourself, not the world," for one gloriously humbling reason: nobody except the person who made it had actually used it yet. The fake focus group even named the exact kind of user we should stop chasing. The tool told its own creator to sit down. That is the whole point of the thing.
- **A little compliance-reminder app.** Genuinely handy, genuinely annoying to live without. But the research dug up a free thing that already did the job. Verdict: keep it for yourself, don't try to sell it. That saved weeks of shoving a boulder uphill.

You can always overrule it. It just won't flatter you to keep you happy.

---

## "Hang on, a fake focus group? That sounds made up."

Totally fair. Here's why it isn't snake oil:

- **The fake customers are built from real ones.** Forge reads actual reviews, actual forum rants, actual questions real people asked about your kind of product, and builds its test crowd out of all that. They gripe the way your real market gripes, not the way a chirpy robot does.
- **It counts the crowd honestly.** Your own opinion gets weighted at its true size (small), not cranked up just because you're excited. An idea can't "win" simply because the simulation liked it.
- **It's a smoke alarm, not the fire department.** The fake audience is there to catch obvious duds and surface the real objections early, before you burn actual people's goodwill. The real tests are strangers paying and a real person using it. Forge never counts a simulation as either one.
- **And no, it's not magic. We checked.** Grounded fake audiences land around [85 percent as reliable as asking a real person the same thing twice](references/synthetic-audience-evidence.md). That gets you to the starting line fast and cheap. Real humans carry you the rest of the way.

Oh, and Forge is free and open-source, and so is everything it uses. No paid tier, no "upgrade to unlock," nothing to buy. If it felt too good and you were bracing for the catch, there isn't one.

---

## What actually happens, start to finish

Forge is one agent you talk to. It works out what your idea needs next and does that part. This is the usual order, cheap stuff first, so the expensive stuff (building) only happens to an idea that earned it.

```mermaid
flowchart TD
    A["💡 GET THE IDEA STRAIGHT<br/>who it's for · what would make us say no"] --> B
    B["🔎 HEAR REAL PEOPLE<br/>Facebook groups · forums · reviews · what they already pay for"]
    B --> V{"⚖️ THE VERDICT"}
    V -->|"real pain,<br/>it's yours"| SELF["🛠️ BUILD FOR YOURSELF"]
    V -->|"a market you<br/>can reach"| MKT["🚀 TEST IT WITH BUYERS<br/>3 paying strangers in 48 hours"]
    V -->|"doesn't hold up"| STOP["🛑 DON'T BUILD IT"]
    SELF --> C
    MKT --> C
    C["🔨 BUILD IT<br/>short spec · small working pieces"]
    C --> D["🧪 TRY TO BREAK IT<br/>then hand it to a real person"]
    D --> E["📣 GET IT TO MARKET<br/>one buyer · one message · one place to pay"]
    E --> F["📦 KEEP THE LESSONS"]

    style V fill:#ff8c00,stroke:#333,color:#000
    style STOP fill:#c0392b,stroke:#333,color:#fff
    style SELF fill:#2c3e50,stroke:#333,color:#fff
    style MKT fill:#27ae60,stroke:#333,color:#fff
```

In plain words:

1. **Get the idea straight.** Who it's for, and what would make us say no. That gets written down first, so the bar can't quietly bend later.
2. **Hear real people.** Forge writes the questions for [Muse](https://muse.ai), which can point you to the Facebook groups your buyers use and help pull out what they say. It reads forums and reviews too. You get their actual words about the problem and the fixes that let them down.
3. **Get a verdict**, along with the best argument against it.
4. **Test it with buyers.** If you want to sell it, make one offer at one price and see if three strangers pay within 48 hours. Forge drafts everything. Nothing goes out until you say so.
5. **Build it** in small pieces that work.
6. **Try to break it**, then use it for real and fix what drove you nuts.
7. **Get it to market.** A short launch plan, or a diagnosis if it's already out there and not selling.

You can jump in anywhere. Forge asks before it posts, contacts, spends, publishes or deletes anything.

Forge also has guides for the cases that don't fit that path:

- **Several finished things and one to sell.** A checklist for choosing, and a separate one for PDFs, templates and other files, covering every page, link targets, the affiliate program's rules for that medium, image rights, AI-image disclosure, screen-reader order and whether the listing matches the file.
- **Research you can't finish.** If Muse, a private group or ten named buyers aren't reachable, Forge says the evidence is incomplete and caps its verdict. It never fills the gap with made-up scores.
- **A small private build to learn from.** Strict time caps, no payments, no outsiders, never proof of demand.
- **Games.** A separate `forge-games` agent (for Claude and Codex) checks that the game really plays, on the real device, and that real people want to keep playing.
- **App screens.** A design standard with task checks for access and recovery.
- **Video ideas.** Two scripts check 50 thumbnail candidates and the viewer payoff evidence.

---

## Try it in five minutes

Forge lives inside [Claude Code](https://claude.com/claude-code). That's the one techy sentence, I promise.

```bash
git clone https://github.com/AdamGarceau/forge.git
cd forge && ./install.sh
```

Then you just... talk to it:

> "I have an idea for an app that helps dog walkers keep track of clients."
>
> "Should I build a tool that plans my meals for the week?"
>
> "Is this even worth building?"

You never have to say the word "Forge." It notices you're about to build something and quietly takes the wheel. Want a whole session with it? Run `claude --agent forge`, or `claude --agent forge-games` for a game.

Already using Forge? Run `/forge-update`. Projects you started on 1.x still open, and the old tools are in [`legacy/`](legacy/README.md).

New here? [QUICKSTART.md](QUICKSTART.md) runs the whole thing on an example in five minutes. The one-time setup (a free download or two) lives in [SETUP.md](SETUP.md).

---

## Forge + GSD, in one breath

Forge doesn't reinvent the actual building. For that it leans on [GSD](https://github.com/open-gsd/gsd-core), a free tool that turns a plan into working, tested code.

Picture it like this: GSD is a very good contractor. Forge is the part that makes sure you're building a house someone wants to live in, then walks through it afterward to check that the doors actually close.

The installer offers to add GSD for you. Forge checks whether GSD is installed: if it is, Forge uses it as the build engine (the disciplined, resumable path — that's the default, not an option); if it isn't, Forge suggests it and offers to install it, and only builds by hand if you decline. Not affiliated — they just get along.

---

## Under the hood, for the builders

The fake focus group reads its people from a persona library (`personas/README.md`): one sourced panel per audience, loaded and extended by every run rather than reinvented, with a `Sources:` line on every segment so nobody can extrapolate a market from six comments.

Not your first rodeo? Here's what's actually happening, minus the hand-holding.

**Forge wraps your build, it doesn't replace it.** You keep your setup. Forge covers the thinking before and the testing and selling after; the build itself hands off to GSD or your existing Claude Code flow and respects your `.planning/` state. Nothing to abandon. Slogan version: *Forge is Step 0. GSD is the build.*

**It's an agent, not a state machine.** Older versions ran on numbered gates and a state file that scripts had to approve. Now the whole thing is one readable file, [`agents/forge.md`](agents/forge.md), with short guides next to it. It keeps plain notes in `FORGE.md` so you can stop and pick up later.

**The "fake focus group" is grounded, not vibes.** This is the part skeptics rightly poke at, so here's the actual mechanism:

- A research pass mines real reviews, forum threads, and Q&A for your category and pulls the *verbatim* language real buyers use: the actual objections, the exact situations that trigger a purchase.
- The personas are built from that indexed language, then weighted by population share (your own persona included at its real, small size). They argue like the market, not like a helpful assistant reflecting your own bias back at you.
- It runs on **local, free models** (Ollama by default, or hosted Claude if you'd rather), so it's a cheap filter you can run a hundred times, not a metered API you're scared to touch.
- One of the agents is named **Reggie**. Reggie's entire job is to hate your idea and try to kill it. Reggie is an a-hole. But he's the good kind of a-hole, the coworker who doesn't want you to fail, not the yes-man who lets you find out the hard way. If Reggie can't kill your idea, that's the signal. If he can, better now than after you shipped. He rides along the whole build heckling you (Claude spends half of it apologizing for him), you can summon him anytime with `/reggie`, and yes, he shows up as a little animated a-hole right there in your terminal.

**It's a filter, not an oracle.** The synthetic pass catches obvious losers and surfaces objections before you spend real-user goodwill. The only real checks are actual humans using it and paying for it, and Forge won't let you pretend you skipped them.

**The tooling is plain and readable.** The synthetic-audience scripts are a couple hundred lines of stdlib Python plus curl. Open them, read the exact prompt they send, fork them if your question set is different. No black box, no lock-in.

---

## Where it came from

Forge was reverse-engineered from three things that genuinely worked:

- **[DEADRECKON](examples/deadreckon.md)**: an offline Army map app, built from a photo of a field manual, over lunch, from a phone. It went through the entire gauntlet and held up out in the field. This is the proof.
- **A compliance tracker** whose own review politely said, "yeah, keep this one to yourself."
- **Nudge**: a real, live app, built in 266 tiny checked steps. The proof it holds up on something serious.

---

Thanks to Noah Kagan, whose [Million Dollar Weekend test](https://noahkagan.com/validate-a-business-idea/) is the idea behind the 48-hour buyer test, and to Matt Pocock, whose [skills](https://github.com/mattpocock/skills) shaped the spec step.

---

<div align="center">

*Built by [Adam Garceau](https://github.com/AdamGarceau). Forged, not vibe-coded.*

</div>
