"""Check choreography JSON without opening Blender.

python check_choreo.py choreo/*.json

Catches typos and bad values. It does not judge reach: fight_previz.py does that.
"""
import ast
import json
import re
import sys
from pathlib import Path

TOP = {"fps", "gap", "offset", "waist_lead", "end", "A", "B"}
KEYS = {"f", "stance", "lead", "move", "waist", "lean", "L", "R", "kick"}
TARGETS = {"head", "chest", "ribs", "shoulder_L", "shoulder_R", "wrist_L", "wrist_R"}


def load_stances():
    """Read the stance names from fight_previz.py, which cannot be imported outside Blender."""
    tree = ast.parse(Path(__file__).with_name("fight_previz.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "STANCES":
            return {k.value for k in node.value.keys}
    raise SystemExit("STANCES not found in fight_previz.py")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def target_error(v, words):
    if isinstance(v, list):
        return None if len(v) == 3 and all(map(is_num, v)) else "a position needs three numbers"
    if v in words:
        return None
    m = re.fullmatch(r"opp:([A-Za-z_]+)([+-]\d+(\.\d+)?)?", v) if isinstance(v, str) else None
    return None if m and m[1] in TARGETS else f"unknown target {v!r}"


def check(data, stances):
    """Return a list of problems, empty when the file is fine."""
    if not isinstance(data, dict):
        return ["the file must hold one JSON object"]
    errs = [f"unknown field {k!r}" for k in sorted(set(data) - TOP)]
    for k in ("fps", "gap", "offset", "waist_lead", "end"):
        if k in data and not is_num(data[k]):
            errs.append(f"{k} must be a number")
    for who in "AB":
        keys = data.get(who)
        if not isinstance(keys, list) or not keys:
            errs.append(f"{who} needs a list with at least one key")
            continue
        last = -1
        for i, k in enumerate(keys):
            if not isinstance(k, dict) or type(k.get("f")) is not int or k["f"] < 0:
                errs.append(f"{who}[{i}] needs a whole frame number f, 0 or more")
                continue
            at = f"{who} frame {k['f']}"
            if k["f"] <= last:
                errs.append(f"{at}: frames must increase")
            last = k["f"]
            errs += [f"{at}: unknown field {x!r}" for x in sorted(set(k) - KEYS)]
            if "stance" in k and k["stance"] not in stances:
                errs.append(f"{at}: unknown stance {k['stance']!r}")
            if "lead" in k and k["lead"] not in ("L", "R"):
                errs.append(f"{at}: lead must be L or R")
            errs += [f"{at}: {x} must be a number" for x in ("move", "waist", "lean") if x in k and not is_num(k[x])]
            for x in ("L", "R", "kick"):
                e = target_error(k[x], (None,) if x == "kick" else ("guard", "hip")) if x in k else None
                if e:
                    errs.append(f"{at}: {x}: {e}")
        if is_num(data.get("end")) and last > data["end"]:
            errs.append(f"{who} has a key at frame {last}, after end {data['end']}")
    return errs


def main(paths):
    if not paths:
        raise SystemExit(__doc__)
    stances, bad = load_stances(), 0
    for p in paths:
        try:
            errs = check(json.loads(Path(p).read_text(encoding="utf-8")), stances)
        except (OSError, ValueError) as e:
            errs = [str(e)]
        print(f"{'FAIL' if errs else 'ok  '} {p}")
        for e in errs:
            print(f"     {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
