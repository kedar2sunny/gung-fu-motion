# Gung Fu Motion

A [Claude Code](https://claude.com/claude-code) skill for believable martial arts movement in **Blender** and **AI video tools** (Seedance, Kling, Veo, Higgsfield, Runway and others).

| Dissolve and counter | Step back, side kick | Lead and trap |
|---|---|---|
| ![Dissolve and counter](media/01_dissolve_counter.gif) | ![Side kick](media/03_step_back_side_kick.gif) | ![Lead and trap](media/10_lead_and_trap.gif) |

## What is inside

- Ten stances with weight splits
- Seven motion rules: waist leads, dissolve instead of clash, block and hit as one action
- A library of fight exchanges with beat timing
- AI video prompt template and fixes for floaty or merged limbs
- A Blender script that turns a small JSON file into a two-fighter previz, with IK control empties for driving a real rig

## Install

In Claude Code:

```text
/plugin marketplace add kedar2sunny/gung-fu-motion
/plugin install gung-fu-motion@gung-fu-motion
```

Or copy `skills/gung-fu-motion` into `~/.claude/skills/`. Then ask Claude for a fight scene, a stance or a training montage.

## Previz without Claude

```bash
cd skills/gung-fu-motion
blender -b --factory-startup -P scripts/fight_previz.py -- --choreo scripts/choreo/01_dissolve_counter.json --out out/ex01 --render --save
```

Tested on Blender 5.2, Windows. See [blender.md](skills/gung-fu-motion/references/blender.md) for the JSON format.

## Contribute

New fight exchanges are one small JSON file each, and several are waiting to be made. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Source and credit

Movement principles are summarised in original wording from *Chinese Gung Fu: The Philosophical Art of Self-Defense* by Bruce Lee (1963). No text, photos or drawings from the book are included. Buy the book for the real thing. This project is unofficial and is not affiliated with or endorsed by Bruce Lee Enterprises or the publisher.

For animation and fiction only, not self-defence instruction.

## License

[MIT](LICENSE)
