# Blender

## Previz script

`scripts/fight_previz.py` builds two mannequins, solves arms and legs with IK, places the pelvis from the stance's weight split, runs the waist ahead of the hands, bakes every frame, and adds floor, light and a side camera. It clears the scene in background mode only; in an open session it adds a new scene.

```bash
blender -b --factory-startup -P scripts/fight_previz.py -- --choreo scripts/choreo/01_dissolve_counter.json --out out/ex01 --render --save
ffmpeg -framerate 24 -i out/ex01/frame_%04d.png -c:v libx264 -pix_fmt yuv420p out/ex01.mp4
```

`--stances` instead of `--choreo` lays out all ten stances in a row. `--res 1280x720` sets size.

Included: `01_dissolve_counter`, `03_step_back_side_kick`, `10_lead_and_trap`.

## Choreography JSON

```json
{"fps": 24, "gap": 1.3, "waist_lead": 3, "end": 40,
 "A": [{"f": 0, "stance": "chung_sik"},
       {"f": 14, "stance": "gung_bo", "move": 0.35, "waist": -30, "L": "opp:head"}],
 "B": [{"f": 0, "stance": "chung_sik"},
       {"f": 15, "waist": 35, "R": "opp:wrist_L"}]}
```

| Field | Meaning |
|---|---|
| `gap` | Metres between fighters at the start. Working exchanges sit around 1.15 to 1.4 |
| `offset` | Sideways offset between them so lead legs do not collide. Default 0.22 |
| `waist_lead` | Frames the waist runs ahead of the hands |
| `end` | Last frame |
| `f` | Frame. Values are held until the next key that changes them |
| `stance` | Key from stances.md |
| `lead` | `L` or `R` foot in front |
| `move` | Metres advanced from the start position |
| `waist` | Degrees. Positive turns to the fighter's left |
| `lean` | Degrees forward. Negative recoils |
| `L`, `R` | Hand: `guard`, `hip`, `[forward, left, up]` in metres, or `opp:` target |
| `kick` | `opp:` target or position for the front foot, `null` to put it down |

Opponent targets: `head`, `chest`, `ribs`, `shoulder_L`, `shoulder_R`, `wrist_L`, `wrist_R`. `head`, `chest` and `ribs` mean the front surface. For kicks add about `-0.08`, because the target is the ankle. Append an offset in the attacker's own axes, for example `"opp:head-0.12"` stops 12 cm short.

The script prints how far each `opp:` target was missed because the limb was too short. Fix it with `move`, not by stretching.

## To a real character

The script also bakes empties: `A_ctl_pelvis`, `A_ctl_chest`, `A_ctl_head`, `A_ctl_hand_L/R`, `A_ctl_foot_L/R`, and the same for `B`. On a rig with IK controls, add Copy Location from the matching empty, set influence, then bake with NLA > Bake Action (visual keying). Scale the rig close to 1.75 m first. Pose fingers, feet and face by hand.

Mocap can supply the base instead. Then use this skill as a correction pass: fix pelvis over support leg, add waist lead, extend the attacker's follow-through.

## Polish (craft)

- **Spacing:** slow leave, fast middle, sharp arrival. A punch covers most of its distance in 2 to 4 frames.
- **Contact:** attacker reaches contact on frame N, the target reacts on N or N+1. A one or two frame hold sells impact; longer looks like lag.
- **Overlap:** hips, chest, shoulder, elbow, wrist, each a frame or two later. Sash and sleeves trail further.
- **Feet:** lock the support foot in world space.
- **Camera:** 35 to 50 mm, chest height, side-on, small push with the attacker. Do not cross the line between them in the middle of an exchange.
- **Motion blur:** shutter 0.5. Too much hides the choreography.
