# Game feel checklists

Apply these at the prototype step, before any content exists. Feel is a precondition, not a polish pass. Every item is a named technique with a number attached. If you skip one on purpose, write down why in your notes. "We'll do it later" is not a reason.

A mark of ⛔ means must-have for that genre. Frame counts assume 60 fps. Halve them at 30.

---

## Universal - every genre

| Technique | Target | Why |
|---|---|---|
| **Sound on every player action** | 100% coverage | Silence on input reads as a dropped input, even when it registered. |
| **Something moves on every impact** | shake, flash, particle, or scale pop | Impact with no reaction reads as a bug. |
| **Easing on everything that moves in the UI** | no linear tweens | Linear motion is the single loudest "unfinished" tell. |
| **Camera leads the player** | look-ahead in the direction of travel | Reduces the feeling of being shoved from behind. |
| **Hit-stop on significant impacts** | 2-6 frames of freeze | The cheapest weight there is. |
| **No input dropped during a transition** | buffer across state changes | See input buffering below. |

**Juice it or lose it** is the reference: the same prototype with and without
these reads as two different-quality games. But juice never rescues a failed
prototype, and using it to argue one away is the failure mode to watch for.

---

## Platformer

The two non-negotiables first. A platformer missing these doesn't feel
"unpolished" - it feels like the game is cheating the player.

| Technique | Target | Notes |
|---|---|---|
| **Coyote time** ⛔ | 5-10 frames (~80-160 ms) | Jump still registers this long after walking off a ledge. Below 4 frames it's imperceptible; above ~12 it starts to feel floaty. |
| **Input buffering** ⛔ | 5-10 frames (~80-160 ms) | A jump pressed just before landing fires on landing instead of being discarded. Applies to every timing-critical input, not just jump. |
| **Variable jump height** | release cuts upward velocity | Tap = short hop, hold = full jump. Implement as "on release, clamp upward velocity," not as a separate jump. |
| **Asymmetric gravity** | fall gravity 1.5-2× rise gravity | Rises float, falls commit. Almost every good platformer does this. |
| **Apex hang** | reduced gravity + slight speed boost near apex | Buys the player a beat to aim the landing. |
| **Acceleration / deceleration** | ~4-8 frames to max speed, ~4-8 to stop | Instant is twitchy, slow is mushy. Tune these two numbers before anything else. |
| **Corner correction / ledge nudge** | nudge up to ~1/4 tile | A jump that clips a corner gets pushed past it instead of stopping dead. |
| **Landing recovery** | 0 frames unless the design wants weight | Free-to-move on landing unless you are deliberately buying weight. |

**Tuning order:** acceleration/deceleration → jump height + gravity split →
coyote time → buffering → apex hang → corner correction. Do not tune two at
once; you will not know which one you fixed.

**Tune by OUTCOME, not by the raw value.** State the target in units a player
can see - *"the jump clears three tiles and takes 0.4 s to the apex"*, *"top
speed crosses the screen in two seconds"* - then move whichever numbers get you
there. The raw values are an implementation detail of your physics integrator
and they are not portable, not comparable to any other game, and not meaningful
to the person testing it.

This matters most for the **tuning panel**, which is where the raw-value habit
hides. A live panel of twenty float rows (`jump velocity`, `gravity rising`,
`apex threshold`, `apex gravity x`) is a genuinely useful tool that almost
nobody can drive, because no row says what it *does* and no combination of rows
states the outcome. Two cheap fixes, in order: **(1)** put the outcome on the
screen - measure and display apex height in tiles and time-to-apex in seconds
while the values move; **(2)** ship named presets that encode outcomes
("floaty", "snappy", "heavy") so the panel opens on a known-good point rather
than on twenty numbers and a memory. Adding rows is not the third fix.

---

## Twin-stick / top-down shooter

| Technique | Target | Notes |
|---|---|---|
| **Projectiles spawn at the weapon, not the body centre** | - | Otherwise near-range shots visibly miss. |
| **Aim assist / snap cone** | 3-8° on a gamepad | Required on a stick, optional on a mouse. |
| **Enemy telegraph window** | 12-20 frames before a damaging action | The difference between "hard" and "unfair." |
| **Invulnerability frames after a hit** | 30-60 frames, visibly flashing | Prevents the instant-death chain that players read as broken. |
| **Player hurtbox smaller than the sprite** | ~60-75% | Generosity toward the player, always. |
| **Enemy hitbox larger than the sprite** | ~110% | Same generosity, other direction. |
| **Knockback on the shooter** | small, on heavy weapons | Weight, cheaply. |

---

## Racer / vehicle

| Technique | Target | Notes |
|---|---|---|
| **Collision scrubs speed, never stops** | lose 20-40%, keep control | A full stop ends the run emotionally. |
| **Camera FOV widens with speed** | ~+10-15° at top speed | The main source of the sensation of speed. |
| **Speed lines / particles above a threshold** | fade in over ~1s | Reinforces the FOV change. |
| **Drift assist** | counter-steer help under a threshold | Playable by someone who has never played a racer. |
| **Rubber-banding** | only for a family/party game, and say so | Keeps the last player in the race; a purist's poison and a party game's oxygen. |
| **Respawn is instant and forward-facing** | <1s | Waiting is the least fun state a racer has. |

---

## Puzzle

| Technique | Target | Notes |
|---|---|---|
| **Undo** ⛔ | unlimited, one button | The single highest-value feature in the genre. |
| **Instant restart** ⛔ | one button, no confirm dialog | A confirm dialog on restart is a design smell. |
| **No fail state on input** | invalid moves do nothing, visibly | Punishing a mis-drag punishes motor control, not thinking. |
| **Generous drag/drop targets** | ~1.5× the visual | Especially on touch. |
| **Move preview** | show the result before committing, where the genre allows | Turns guessing into planning. |
| **No timer unless the timer is the game** | - | A timer converts a thinking game into a reflex game. |

---

## Brawler / fighting

| Technique | Target | Notes |
|---|---|---|
| **Hit-stop** ⛔ | 4-10 frames, scaled by damage | The genre's core feel mechanic. |
| **Input buffering through recovery** ⛔ | 5-10 frames | Combos are impossible without it. |
| **Cancel windows** | defined per move, documented | The whole depth budget lives here. |
| **Knockback + hitstun scaling** | with damage | Reads as escalation. |
| **Player-favourable hitbox asymmetry** | as per twin-stick | Same rule. |
| **Screen shake scaled to impact** | small, or it becomes noise | Every hit shaking equally means no hit matters. |

---

## Local multiplayer - any genre (add to the genre list)

| Technique | Target | Notes |
|---|---|---|
| **Player identification is never colour alone** ⛔ | colour + shape/icon/outline | Also fixes "which one am I" for everyone, not only colour-blind players. |
| **Instant rematch** ⛔ | one button, no menu | The rematch request is the real playtest score. |
| **Eliminated players get something to do** | spectator camera, hazard control, countdown | Dead time kills a party game faster than bad mechanics. |
| **Drop-in / drop-out** | mid-session, no restart | Children leave the room. |
| **Text readable at couch distance** | test at 8-10 feet on the real TV | Not a monitor at desk distance. |
| **Controller assignment is visible and reassignable** | - | The most common source of "it's broken" in a living room. |
