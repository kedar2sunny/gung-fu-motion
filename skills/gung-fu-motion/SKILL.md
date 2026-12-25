---
name: gung-fu-motion
description: Choreograph believable kung fu / gung fu / martial arts movement for Blender animation and AI video tools (Seedance, Kling, Veo, Higgsfield, Runway and similar). Gives stances with weight splits, waist-led strikes and deflections, ready-made fight exchanges, a Blender two-fighter previz script, and prompt patterns. Use when a video needs a fight scene, sparring, a martial arts training montage, a stance or kata, a kick or punch that looks weightless or fake, or a fight blockout to drive an AI video model.
---

# Gung Fu Motion

Fights look fake when weight, waist and timing are wrong, not when the technique is too simple. This skill supplies those three things.
Movement facts come from *Chinese Gung Fu: The Philosophical Art of Self-Defense* (Bruce Lee, 1963), restated for animation. Items marked **(craft)** are animation advice added here, not from the book.

## Pick a route

| Need | Do |
|---|---|
| Blender fight or stance animation | Read [blender.md](references/blender.md), run `scripts/fight_previz.py` |
| AI video from text or image | Read [ai-video-prompts.md](references/ai-video-prompts.md) |
| Exact choreography in AI video | Previz in Blender first, then use the clip as motion reference in a model that accepts one |
| What stance or move to use | [stances.md](references/stances.md), [exchanges.md](references/exchanges.md) |

Works alongside `blender-film` (lighting, camera, render), `universal-video-prompt-skill` and `seedance-2-5-skill` (prompt compile and submission), when installed. This skill only owns the body movement.

## Workflow

1. **One-line story.** Who wants what, who is calmer, how it ends.
2. **Cast contrast.** One wastes motion, one does not. Give them different silhouettes and clothing colours so limbs stay readable.
3. **Choose 1 to 3 exchanges** from the library. One exchange is about 1.5 to 3 seconds **(craft)**.
4. **Write each beat as**: stance, weight split, waist direction, deflecting hand, striking hand, end pose.
5. **Previz** in Blender, or go straight to a prompt for a single simple exchange.
6. **Check** against the list below before spending render time or credits.

## The seven motion rules

1. **Waist first.** The waist turns, then shoulder, elbow and hand follow. It powers strikes and also carries incoming force away. Offset the waist 2 to 4 frames ahead of the hand at 24 fps **(craft)**.
2. **Dissolve, do not clash.** A block is an arc that redirects the punch past the body. The attacker's arm keeps travelling; it does not stop dead against a wall.
3. **Block and hit are one action.** The deflecting hand and the striking hand arrive together, or in one unbroken curve.
4. **No dead stops.** The end of one movement is the start of the next. Vary speed instead of pausing.
5. **Follow the withdrawal.** The best counter lands while the attacker is pulling a hand back.
6. **Spare hand on guard.** The hand that is not working sits near the centre line, never dangling.
7. **Economy.** The skilled fighter moves less. Big wind-ups and spins belong to the losing character.

**Yin and yang as timing:** alternate soft and firm. Loose travel, brief firmness at contact, loose again. Neither fighter is fully stiff or fully limp.

## Range

| Range | Use |
|---|---|
| Far | Kicks, at belt height or lower for a realistic look |
| Middle | Straight punch, finger jab, back fist, palm edge |
| Close | Elbow, knee, trapping, throw |

An elbow from far range or a high kick from close range reads as wrong. High kicks are a training and spectacle choice: use them only when the style is deliberately theatrical.

## Check before final render

- Does the pelvis sit over the leg that is meant to carry the weight?
- Is the support foot flat and still during a kick?
- Does the waist visibly turn before the hand lands?
- Does the struck body react at the contact frame and in the direction of the force?
- Can you read both silhouettes with the picture in black?
- Is the free hand on guard?
- Does each fighter keep two arms and two legs through every crossing? (AI video)

## Boundaries

- Use original characters. Do not generate a realistic likeness of Bruce Lee or any other real person, and do not imply endorsement.
- This is for staging fiction, not self-defence instruction. The book aims some counters at eyes, throat and groin; the library redirects them to chest, shoulder or a stop just short, which also avoids many model content filters.
- Do not copy the book's text, photos or drawings into output.
