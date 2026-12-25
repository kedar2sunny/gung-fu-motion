# AI video prompts

Everything here is prompt craft rather than book content. Model limits change: check the current duration, reference and audio options of your tool before writing.

## Rules

1. **One exchange per shot.** Two people crossing arms is where limbs merge. Cut between exchanges.
2. **Describe physics, not style names.** "Bow stance" may be ignored. "Front knee bent, back leg straight, most weight on the front foot" is visible. Use both.
3. **Order cause before effect:** waist, deflection, strike, reaction.
4. **Say what the attacker's arm does after the deflection.** Otherwise it freezes or bounces.
5. **Give an end pose.** It stops drift and gives a clean cut point.
6. **Side-on camera, full bodies, feet in frame** for choreography. Move closer for reaction shots.
7. **Distinct clothing** for each fighter, named every time ("the fighter in grey").

## Template

```text
[Shot] Full-body side view, both fighters head to toe, camera steady with a slight push in.
[Cast] Fighter in grey, broad and tense. Fighter in dark blue, slim and relaxed. Original characters.
[Place and light] ...
[Action] Grey drives forward, front knee bent, back leg straight, and throws a straight left punch.
Blue stays in place, weight on the back leg. Blue's waist turns first, then the forearm rises in a
smooth arc and guides the punch past the shoulder. Grey's arm keeps travelling and Grey tips off balance.
In the same unbroken motion Blue's open hand moves forward and stops just short of Grey's face.
Blue's other hand stays at the chest on guard.
[End] Both hold: Blue upright and calm, Grey leaning forward, eyes on the hand.
[Physics] Feet planted, cloth follows the waist turn, small dust at Grey's front foot.
[Avoid] Extra limbs, merging arms, floating feet, spinning, slow-motion ghosting.
```

If the tool has no negative field, turn the last line into positives: "each fighter has two arms and two legs, feet stay planted".

## Fixes

| Problem | Change |
|---|---|
| Floaty | Add weight split, planted foot, dust, cloth lag |
| Looks like dancing | Add reaction and loss of balance on the attacker |
| Block looks like a wall | "guides the arm past", "arm continues beyond the shoulder" |
| Block, pause, hit | "in the same unbroken motion" |
| Arms merge | Side view, more distance, contrasting sleeves, fewer beats |
| Random spinning | Name the single waist turn and its direction |
| Refused by a filter | "sparring", "choreographed", "stops just short"; no injury words. If still refused, change the scene rather than disguising it |

## Blender previz as motion reference

1. Run the previz script and render the clip.
2. Give it to a model that accepts a video reference, with one still per character.
3. State roles: video controls staging, timing and camera; stills control appearance. Say not to copy the grey mannequin look.
4. No video reference support? Use rendered frames as first and last frame.

## Shot pattern

Wide for the read, medium for the exchange, close on the waist or feet, close on the face, wide for the result. Match cuts on movement: cut while the arm is travelling, not after it lands.

Sound: cloth snap on the waist turn, foot scuff before contact, short dry contact, then breath. Quieter hits suit the calmer fighter.
