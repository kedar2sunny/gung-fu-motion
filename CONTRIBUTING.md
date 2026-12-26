# Contributing

The most useful contribution is a new fight exchange. It is one small JSON file, with no Python needed.

## Exchanges that need a JSON file

The previz stages two fighters, so these from the [exchange library](skills/gung-fu-motion/references/exchanges.md) fit it as it stands:

- [ ] 1: punch lifted in an arc, open-hand strike stops at the face
- [ ] 2: left then right punch, block and hit twice
- [ ] 4: hook then uppercut, side step and jab
- [ ] 8: side kick hooked down, low counter kick
- [ ] 9: push deflected, then a knee

Exchanges 5, 6, 11, 15, 16 and 19 involve grips, throws or more than two people, so the script would need work first. Open an issue before starting one.

## Add an exchange

1. Copy the closest file in `skills/gung-fu-motion/scripts/choreo/` and name it `NN_short_name.json`. The fields are explained in [blender.md](skills/gung-fu-motion/references/blender.md).
2. Check it for typos. This needs Python only:

   ```bash
   python skills/gung-fu-motion/scripts/check_choreo.py skills/gung-fu-motion/scripts/choreo/NN_short_name.json
   ```

3. Render it in Blender with the command in the README. Fix any `MISS` lines by changing `move`.
4. Open a pull request with a GIF or a few frames, so the movement can be reviewed.

## Other help

Corrections from martial artists, rig retargeting notes, prompts that worked in a named video model, and results on macOS or Linux are all welcome.

## Ground rules

- Original wording only. Do not copy text, photos or drawings from books or films.
- No likeness of a real person.
- Run `python -m unittest discover -s tests` before you open a pull request.
- Contributions are released under the [MIT License](LICENSE).
