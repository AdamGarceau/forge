# Games

A game can be wanted and work perfectly and still be dead on arrival. Ordinary software is good when it does its job. A game is good when it's fun, and nothing else in Forge measures that. This guide adds the checks for games. Everything else in Forge (honest verdicts, asking before acting, building small) still applies.

Two rules sit above the rest.

- **Fun is judged by real people playing.** Not by tests, not by a simulated audience, not by you. A model can't tell you a jump feels mushy. Any number that claims to score enjoyment is deleted, not discounted.
- **A game is not an animation posing as one.** A button that plays a movie, follows a fixed path or jumps to a pre-made state isn't gameplay. Gameplay is the player's actions changing the game's state, with the game answering.

## The checks, in order

Don't start the next one until the last one passes. The person can overrule a check. Write down that they did.

**0. The loop and the kill bar.** Before building, write down: the core loop in one sentence (what the player does over and over: verb, then state change, then feedback); the fantasy (what the player gets to feel); what would make you cancel it (not fun after one fair tuning pass, only fun because it's new, no longer fun to build, content budget doubles); the target device; who judges fun, and when. And the content budget as a number: levels, enemies, tracks, characters. Changing it later is a written decision with a reason.

For a game made for family or friends, skip the market research and say you skipped it. Don't invent buyer scores or fun scores. For a game to sell, do the normal market work in `real-language.md` and `buyer-test.md`.

**1. Toolchain.** Only for a console, handheld, microcontroller, homebrew or other unusual target. Skip it for a game that runs in a browser or on this computer. On the real device, check: the toolchain installs on this machine (watch for processor type), the stock hello-world builds, it runs in the emulator, it runs on the real hardware by the real way you'll deploy, the graphics library draws one sprite at the right size, every input device registers a press, and the hardware version matches what you plan to promise. A phone browser prototype proves nothing about firmware, a touchscreen, memory, power, frame rate or feel. Mark anything unverified OPEN. Also look once for a shipped original game on this target, to learn its asset and deploy path. Finding none is normal.

**2. Prototype.** The smallest thing that could be fun: no art, no menus, no scoring, no audio, rectangles. Test the running software, not a mockup or a screenshot. For each control use real input events, with right and wrong targets, different directions, cancel, pause, and an interruption, and compare what happened with what should have. Apply `game-feel.md` now, not at the end. Then the designer plays it and answers "is this fun?" on a scheduled day, with "no" allowed. If no, you get one honest tuning pass, then you change the loop or cancel. Adding content is not an option.

**3. Spec the slice.** Short and light. A glossary of the game's words, what the first complete moment must contain, what's out, and a second reader's findings.

**4. Vertical slice.** One complete moment at the quality you intend to ship: the full loop start to finish, the right number of players, finished-looking art on at least one screen, sound present, every system the game needs. Not content volume. A real person who didn't build it plays it. If it isn't good, stop. Scaling a mediocre slice makes a big mediocre game.

**5. Build the rest.** Content only after the slice passes. Report built over budgeted as a fraction (6 of 10 levels, not "going well"). Test frame rate on the real device at the end of each phase. Schedule a polish pass for screen shake, hit pause, easing and sound on every action, after the systems work. It never rescues a failed prototype.

**6. Playtest with real people.** Below.

**7. Real device and release.** Performance and safety on the actual hardware, then the exact approved release with a way back. Publishing, accounts, credentials, purchases, firmware writes, uploads and real data need the person's separate yes. Don't copy recognizable protected art or music. Use original art and music you're cleared to use.

## Playtesting

- Decide the one question the session answers ("do the first two minutes make sense without me talking?").
- Start from the real first state: no saved game, no menu open.
- **Don't explain the game.** Hand it over and say "here, play this." If they need your narration, the first ten minutes are broken, and that is the finding.
- **Say nothing during play.** No hints, no encouragement. If asked, say "do whatever seems right," and write down where they asked.
- Watch for: stopping, opening a menu again and again, long pauses, leaving the intended loop (often the best finding), frustration, laughter, and asking to play again without being prompted. That last one counts more than any score.
- Afterward ask few, open questions: "what were you trying to do there?"
- One comment is an outlier. A theme that several players hit is a real problem. Take their symptoms, not their fixes.
- Three to five people is enough for a theme. The same person twice answers a different question: is the second time better?
- Children: get a parent's okay and the child's agreement. Record no names, voices, video or location, only short anonymous notes from the parent. Stay finite and calm: no ads, streaks, losing things, fear of missing out, unfair punishment, social pressure or endless grinding. Honor a break, mute and exit at once.
- Check every screen at the most players, longest names and biggest numbers, by filling in worst-case values (never by faking the drawing code). Remove that test code before committing. Size a box around its content instead of using a fixed number.
- Put each fix on the device while the player is still there, and wait for the deploy's own success message before asking them to test again. Believe the player over your own reading of the code.
- When a change alters what a basic value means (screen width, player count, menu rows), search the code for the old constant.
- Tools that make assets are code too. If the budget changes shape (a fifth character), check the tools still fit.

Simulated users may still check menu and text readability at play distance, color contrast, and accessibility. They produce findings, never a fun score.

## Accessibility

Never rely on color alone to tell players apart: add shape, icon or outline. Text readable at couch distance (test at 8 to 10 feet on the real screen). No important signal by sound alone. Remappable controls. An easier or assist path for someone who can't hit the timing.

## What to report

Per check: PASS, FAIL, OPEN or NOT RUN, with the proof (a trace, a before-and-after state, a render, a device photo). Then the content budget, what really works, what doesn't, what the human must try, and one next step. Automated success is not fun. A simulator is not the device. A local build is not a release. Write every false pass or broken mechanic you find into the project's notes so it becomes a test.
