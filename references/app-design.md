# App design standard

For screens in web apps, installed web apps, dashboards, and native iPhone, iPad, Mac and Android apps. Not for marketing-only sites or background logic. Respect the platform, the product's own style and the person's constraints. Leave unrelated screens alone.

## Before you build: discovery

Look first at what exists: the current screen, task records, reported failures, research, platform limits. Date what you find and note conflicts. Ask only questions whose answers could change a decision. If it's low-risk and easy to undo, pick a provisional default and keep moving. Write one short note per real uncertainty.

Useful questions, for the owner or a real user. Don't contact anyone without a yes.
- What happened the last time you tried this? What did you use instead?
- What did you need to know or do first? What should stand out?
- Where were you, on what device, with what interruptions, light or access needs?
- Which mistake would matter most? How would you notice and fix it?

For each key screen, finish one sentence: "When ___, the user needs to know or do ___ first." Name the one answer or action, what can wait, and what must stay visible for safety or recovery. Write the experience you want, what it costs the user in attention, and why the simplest choice is enough. Keep, add or leave out: compare the three.

## Design choices

1. **Hierarchy.** One answer or action is easiest to find, by eye and in reading order. Supporting detail is quieter. Errors, urgent changes, undo and how fresh the data is stay available.
2. **Spacing.** Start with multiples of 8 (CSS px, pt or dp). Small optical fixes are fine. Keep safe areas and touch targets.
3. **Type.** A few roles: title, main value, body, supporting label. Use native text styles or scalable web units. Let text wrap and stack as the user enlarges it or zooms.
4. **Big picture.** Use a full-bleed original or licensed visual only when the scene itself explains the experience. On tools, forms and dense schedules give the space to the task. Never require a hero image or video loop.
5. **Layers.** Depth separates controls from content. Use platform glass sparingly. Give busy backgrounds, reduced transparency, higher contrast and older devices a solid, high-contrast surface. Test the worst background.
6. **Light and motion.** Use day, night or ambient cues only when they mean something. With Reduce Motion on, drop nonessential movement and keep the outcome. Test high contrast and light and dark modes.

Names, values, state and changes must be available as text and to assistive technology. Never rely on sight, color, light, sound or motion alone. If an image or effect hurts legibility, remove it or put the text on a solid surface.

## Check one important task at a time

Start from a clean first visit with invented records. Write the starting state, the intended change, its scope and what must not change. Give the participant only the situation and the everyday outcome ("It's 4:30. You're leaving for the library. What do you know about Casey's trip, and how recent is that?"). Never name controls, steps or the expected answer. Don't ask for a vote. Keep the answer key to yourself.

Use two starting points in separate fresh runs: **goal first** (a result the person wants) and **change first** (after an interruption or surprise update: "What happened, and what would you do now?").

1. **Find it.** Record the first action, detours, hints, time, and whether they reached the right control without help. A working shortcut nobody finds fails.
2. **Do it.** Reset, point at the target if needed (mark it assisted), and test touch, keyboard and assistive input. A control that looks right but can't be activated fails.
3. **Predict it.** Before they act, ask what will change, for whom, where, for how long. Compare with the real scope after a reload.
4. **Map it.** Give two similar records. Change one. Its controls, focus order, accessible name and confirmation must all name the same record, and the neighbor must not change.
5. **See the outcome.** Test slow acknowledgement, rejection and success. Show draft, pending, confirmed and failed differently, in text too. No false confirmation. A second tap or retry must not double the effect.
6. **Prevent and recover.** Start from the least harmful scope. Cancel leaves everything unchanged. Undo restores the starting state. For something that can't be undone, preview, state the scope and confirm, in a sandbox, and don't promise undo. After an interruption, reload and retry, nothing is lost and focus lands somewhere sensible.

## Before release

Use the running screen, not a screenshot. Check a phone and a wider size, small and enlarged text, 200 percent zoom, spacing, labels, targets, safe areas. Follow the task with a real screen reader and check reading order, names, state and announcements. Check keyboard or switch focus, a visible focus ring, and modal exit and return. Check contrast over the busiest frame, the solid fallback, reduced motion, and that the task works without the effect.

Record the task, device, settings, evidence and result. Mark each check PASS with what you saw, FAIL for a defect, or UNVERIFIED for something you couldn't check. Never infer screen reader behavior from a screenshot or an accessibility tree. Never waive core access. Report what you couldn't check separately, and don't call an incomplete review a pass. Keep your normal approval and release rules.

## What simulated users can and can't do

A simulated walkthrough and a browser can find confusing wording, wrong turns, clipped text and contrast problems. They can't tell you about taste, trust, feeling, whether people will adopt it, or whether real people with disabilities can use it. No score makes up for a failed core task or a failed access check. Verify on a real device and with a real user.

## Sources

[GOV.UK research planning](https://www.gov.uk/service-manual/user-research/plan-user-research-for-your-service) and [moderated usability testing](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing) for ranking uncertainties and giving realistic tasks without the answer. [W3C WAI](https://www.w3.org/WAI/test-evaluate/involving-users/) for combining testing with disabled users and standards checks. [Nielsen Norman Group](https://www.nngroup.com/articles/synthetic-users-vs-human-respondents/) on synthetic users. The split between finding an action and doing it follows Don Norman's *The Design of Everyday Things*. The tests, thresholds and examples here are Forge's own practice.
