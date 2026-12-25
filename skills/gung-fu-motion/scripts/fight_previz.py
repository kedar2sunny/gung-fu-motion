"""Two-fighter gung fu previz for Blender. See references/blender.md.

blender -b --factory-startup -P fight_previz.py -- --choreo X.json --out DIR [--render] [--save]
blender -b --factory-startup -P fight_previz.py -- --stances --out DIR --render
"""
import argparse, json, math, os, re, sys
import bpy
from mathutils import Matrix, Vector

# Body for a 1.75 m figure, metres
THIGH, SHIN, ANKLE = 0.43, 0.42, 0.08
UPPER, FORE = 0.29, 0.31            # FORE runs elbow to palm
HIP_W, SHO_W, TORSO, NECK = 0.10, 0.19, 0.46, 0.23

# front/back = foot (forward, outward); w = share of weight on front foot; h = pelvis height
# fz/bz = ankle lift; fp/bp = foot pitch in degrees, positive raises the toes; kneel = back knee drops
STANCES = {
    "ma_bo":      dict(front=(0.02, .38), back=(-0.02, .38), w=.50, h=.60),
    "gung_bo":    dict(front=(0.42, .12), back=(-0.48, .14), w=.70, h=.74),
    "ding_bo":    dict(front=(0.26, .08), back=(-0.14, .12), w=.20, h=.74, fz=.09, fp=-55),
    "hui_bo":     dict(front=(0.30, .08), back=(-0.14, .14), w=.20, h=.76, fz=.03, fp=-15),
    "chung_sik":  dict(front=(0.28, .13), back=(-0.24, .15), w=.40, h=.79),
    "chuat_sing": dict(front=(0.46, .08), back=(-0.14, .14), w=.20, h=.72, fz=.02, fp=35),
    "lau_ma":     dict(front=(0.18, -.04), back=(-0.22, .04), w=.60, h=.72, bz=.10, bp=-45),
    "kuai_ma":    dict(front=(0.30, .12), back=(-0.38, .12), w=.70, h=.46, bz=.12, bp=-60, kneel=1),
    "tou_bo":     dict(front=(0.24, -.06), back=(-0.12, .02), w=.25, h=.78, fz=.05, fp=-20),
    "tu_ma":      dict(front=(0.24, .10), back=(0.00, .04), w=.00, h=.88, fz=.46, fp=-40),
}
DEFAULT = dict(stance="chung_sik", lead="L", move=0.0, waist=0.0, lean=0.0,
               L="guard", R="guard", kick=None)


def ease(t):
    """Slow leave, fast middle, sharp arrival."""
    t = max(0.0, min(1.0, t)) ** 1.35
    return t * t * (3 - 2 * t)


def fill(keys):
    out, cur = [], dict(DEFAULT)
    for k in sorted(keys, key=lambda k: k["f"]):
        cur = {**cur, **k}
        if cur["stance"] not in STANCES:
            raise SystemExit(f"Unknown stance: {cur['stance']}")
        out.append(dict(cur))
    return out


def span(keys, f):
    if f <= keys[0]["f"]:
        return keys[0], keys[0], 0.0
    for a, b in zip(keys, keys[1:]):
        if f <= b["f"]:
            return a, b, ease((f - a["f"]) / max(1, b["f"] - a["f"]))
    return keys[-1], keys[-1], 0.0


def lerp(a, b, t):
    return a + (b - a) * t


def ik(root, target, l1, l2, pole):
    """Two-bone IK. Returns (mid joint, end joint, shortfall)."""
    d = target - root
    dist = d.length or 1e-6
    reach = min(max(dist, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    n = d / dist
    a = (l1 * l1 - l2 * l2 + reach * reach) / (2 * reach)
    side = pole - n * pole.dot(n)
    side = side.normalized() if side.length > 1e-5 else n.orthogonal()
    mid = root + n * a + side * math.sqrt(max(0, l1 * l1 - a * a))
    return mid, root + n * reach, max(0.0, dist - reach)


class Fighter:
    def __init__(self, name, keys, x, facing, y=0.0):
        self.name, self.keys = name, fill(keys)
        self.base = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(0 if facing > 0 else math.pi, 4, "Z")

    def body(self, f, waist_lead):
        a, b, t = span(self.keys, f)
        wa, wb, wt = span(self.keys, f + waist_lead)
        self.k = (a, b, t)

        def shape(k):
            s, sgn = STANCES[k["stance"]], (1 if k["lead"] == "L" else -1)
            fr = Vector((s["front"][0], s["front"][1] * sgn, ANKLE + s.get("fz", 0)))
            bk = Vector((s["back"][0], -s["back"][1] * sgn, ANKLE + s.get("bz", 0)))
            pel = bk.lerp(fr, s["w"])
            pel.z = s["h"]
            feet = {k["lead"]: (fr, s.get("fp", 0), 0), "R" if sgn > 0 else "L": (bk, s.get("bp", 0), s.get("kneel", 0))}
            return pel, feet

        (pa, fa), (pb, fb) = shape(a), shape(b)
        self.root = self.base @ Matrix.Translation((lerp(a["move"], b["move"], t), 0, 0))
        R = self.root
        pel = pa.lerp(pb, t)
        self.feet = {}
        for s in "LR":
            p = fa[s][0].lerp(fb[s][0], t)
            travel = fb[s][0] - fa[s][0] + Vector((b["move"] - a["move"], 0, 0))
            if travel.length > .06:                         # step, do not slide
                p.z += .05 * math.sin(math.pi * t)
            self.feet[s] = [p, lerp(fa[s][1], fb[s][1], t), lerp(fa[s][2], fb[s][2], t)]
        waist = math.radians(lerp(wa["waist"], wb["waist"], wt))
        lean = math.radians(lerp(a["lean"], b["lean"], t))
        hip_rot = Matrix.Rotation(waist * .4, 3, "Z")
        # lower the pelvis until both planted legs can reach
        for s, sg in (("L", 1), ("R", -1)):
            hip = pel + hip_rot @ Vector((0, HIP_W * sg, 0))
            foot = self.feet[s][0]
            flat = (Vector((hip.x, hip.y)) - Vector((foot.x, foot.y))).length
            top = foot.z + math.sqrt(max(.01, ((THIGH + SHIN) * .995) ** 2 - flat ** 2))
            pel.z = min(pel.z, top)
        chest_rot = Matrix.Rotation(waist, 3, "Z") @ Matrix.Rotation(lean, 3, "Y")
        chest = pel + chest_rot @ Vector((0, 0, TORSO))
        J = dict(pelvis=pel, chest=chest,
                 head=chest + Matrix.Rotation(lean * .6, 3, "Y") @ Vector((.02, 0, NECK)),
                 ribs=pel.lerp(chest, .62) + chest_rot @ Vector((.13, 0, 0)))
        # skin-surface points, what an opponent actually touches
        J["face"] = J["head"] + Vector((.10, 0, 0))
        J["sternum"] = chest + chest_rot @ Vector((.13, 0, -.08))
        for s, sg in (("L", 1), ("R", -1)):
            J["hip_" + s] = pel + hip_rot @ Vector((0, HIP_W * sg, 0))
            J["shoulder_" + s] = chest + chest_rot @ Vector((0, SHO_W * sg, -.03))
        self.J = {n: R @ v for n, v in J.items()}
        self.R3, self.chest_rot = R.to_3x3(), R.to_3x3() @ chest_rot

    def target(self, spec, side, opp, k):
        sg = 1 if side == "L" else -1
        c = self.J["chest"]
        if spec == "guard":
            fwd = .40 if k["lead"] == side else .26
            return c + self.chest_rot @ Vector((fwd, .05 * sg, -.04 if k["lead"] == side else -.14))
        if spec == "hip":
            return c + self.chest_rot @ Vector((.06, .22 * sg, -.36))
        if isinstance(spec, (list, tuple)):
            return self.root @ Vector(spec)
        m = re.fullmatch(r"opp:([A-Za-z_]+)([+-][\d.]+)?", str(spec))
        if not m or m[1] not in opp.J:
            raise SystemExit(f"{self.name}: bad target {spec!r}")
        name = {"head": "face", "chest": "sternum"}.get(m[1], m[1])
        return opp.J[name] + self.R3 @ Vector((float(m[2] or 0), 0, 0))

    def limbs(self, opp, f, misses):
        a, b, t = self.k
        fwd, up = self.R3 @ Vector((1, 0, 0)), Vector((0, 0, 1))
        exact = f in {k["f"] for k in self.keys}
        for s, sg in (("L", 1), ("R", -1)):
            out = self.R3 @ Vector((0, sg, 0))
            tgt = self.target(a[s], s, opp, a).lerp(self.target(b[s], s, opp, b), t)
            el, wr, miss = ik(self.J["shoulder_" + s], tgt, UPPER, FORE, out * .45 - up)
            self.J["elbow_" + s], self.J["wrist_" + s] = el, wr
            if exact and miss > .02 and str(b[s]).startswith("opp:"):
                misses[(self.name, f, s)] = miss
            foot, pitch, kneel = self.feet[s]
            foot = self.root @ foot

            def kick(k):
                on = k["kick"] is not None and k["lead"] == s
                return self.target(k["kick"], s, opp, k) if on else foot
            goal = kick(a).lerp(kick(b), t)
            pole = (fwd + out * .18).lerp(fwd * .5 - up, kneel)
            kn, an, miss = ik(self.J["hip_" + s], goal, THIGH, SHIN, pole)
            if exact and miss > .02 and b["kick"] is not None and b["lead"] == s:
                misses[(self.name, f, "kick")] = miss
            self.J["knee_" + s], self.J["foot_" + s] = kn, an
            p = math.radians(pitch)
            kicking = max(0, min(1, (an - foot).length / .3))
            toe = (fwd * math.cos(p) + up * math.sin(p)).lerp(up * .8 + fwd * .3, kicking)
            self.J["toe_" + s] = an + toe.normalized() * .17 - up * .04 * (1 - kicking)


SEGS = [("pelvis", "chest", .125), ("shoulder_L", "shoulder_R", .065), ("hip_L", "hip_R", .085), ("chest", "head", .045)]
for _s in "LR":
    SEGS += [(f"shoulder_{_s}", f"elbow_{_s}", .046), (f"elbow_{_s}", f"wrist_{_s}", .038),
             (f"hip_{_s}", f"knee_{_s}", .07), (f"knee_{_s}", f"foot_{_s}", .05), (f"foot_{_s}", f"toe_{_s}", .04)]
CTL = ["pelvis", "chest", "head", "wrist_L", "wrist_R", "foot_L", "foot_R"]


def material(name, rgb):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    return m


def sphere_mesh(name, mat):
    import bmesh
    me, bm = bpy.data.meshes.new(name), bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me


def tube_mesh(name, mat):
    import bmesh
    me, bm = bpy.data.meshes.new(name), bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=1, radius2=1, depth=1)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    me.materials.append(mat)
    return me


class Puppet:
    def __init__(self, scene, name, rgb):
        col = bpy.data.collections.new("Fighter_" + name)
        scene.collection.children.link(col)
        body, skin = material(name + "_body", rgb), material(name + "_skin", (.78, .60, .47))
        tube, ball, bare = tube_mesh(name + "_tube", body), sphere_mesh(name + "_ball", body), sphere_mesh(name + "_skin", skin)

        def add(n, data, parent_col=col):
            o = bpy.data.objects.new(f"{name}_{n}", data)
            o.rotation_mode = "QUATERNION"
            parent_col.objects.link(o)
            return o
        self.segs = [(add(f"{a}-{b}", tube), a, b, r) for a, b, r in SEGS]
        self.balls = [(add("head", bare), "head", (.095, .085, .125))]
        for s in "LR":
            self.balls += [(add("hand_" + s, bare), "wrist_" + s, (.055,) * 3)]
            for j, r in (("shoulder_", .062), ("elbow_", .046), ("hip_", .085), ("knee_", .07), ("foot_", .05), ("toe_", .04)):
                self.balls.append((add("j_" + j + s, ball), j + s, (r,) * 3))
        self.ctl = []
        for j in CTL:
            e = add("ctl_" + j.replace("wrist", "hand"), None)
            e.empty_display_size = .06
            e.hide_render = True
            self.ctl.append((e, j))

    def pose(self, J, f=None):
        for o, a, b, r in self.segs:
            d = J[b] - J[a]
            o.location, o.scale = (J[a] + J[b]) / 2, (r, r, d.length)
            q = d.to_track_quat("Z", "Y")
            if f is not None and f > 0 and o.rotation_quaternion.dot(q) < 0:
                q.negate()
            o.rotation_quaternion = q
        for o, j, r in self.balls:
            o.location, o.scale = J[j], r
        for o, j in self.ctl:
            o.location = J[j]
        if f is not None:
            for o in [s[0] for s in self.segs]:
                for path in ("location", "rotation_quaternion", "scale"):
                    o.keyframe_insert(path, frame=f)
            for o in [x[0] for x in self.balls + self.ctl]:
                o.keyframe_insert("location", frame=f)


def stage(scene, center, ortho, res):
    import bmesh
    me, bm = bpy.data.meshes.new("Floor"), bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=20)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material("Floor", (.55, .55, .53)))
    scene.collection.objects.link(bpy.data.objects.new("Floor", me))
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.rotation_euler = 3, (.7, .2, .5)
    scene.collection.objects.link(sun)
    cam = bpy.data.objects.new("SideCam", bpy.data.cameras.new("SideCam"))
    cam.data.lens = 45
    dist = ortho * cam.data.lens / 36
    cam.location = Vector(center) + Vector((0, -dist, .25))
    cam.rotation_euler = (Vector(center) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    r = scene.render
    r.engine = "BLENDER_WORKBENCH"
    r.resolution_x, r.resolution_y, r.resolution_percentage = *res, 100
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = "STUDIO", "MATERIAL", True, True


def main():
    p = argparse.ArgumentParser(prog="fight_previz.py")
    p.add_argument("--choreo")
    p.add_argument("--stances", action="store_true")
    p.add_argument("--out", default="previz_out")
    p.add_argument("--render", action="store_true")
    p.add_argument("--save", action="store_true")
    p.add_argument("--res", default="1280x720")
    a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if bool(a.choreo) == a.stances:
        p.error("give either --choreo FILE or --stances")
    out, res = os.path.abspath(a.out), tuple(int(v) for v in a.res.lower().split("x"))
    os.makedirs(out, exist_ok=True)
    if bpy.app.background:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        scene = bpy.context.scene
    else:
        scene = bpy.data.scenes.new("Previz")
        bpy.context.window.scene = scene

    if a.stances:
        for i, n in enumerate(STANCES):
            x, z = (i % 5) * 1.5 - 3, i // 5
            f = Fighter(n, [dict(f=0, stance=n)], x, 1)
            f.base = Matrix.Translation((x, z * 2.6, 0)) @ Matrix.Rotation(math.radians(-25), 4, "Z")
            f.body(0, 0)
            f.limbs(f, 0, {})
            Puppet(scene, n, (.12, .2, .42)).pose(f.J)
        stage(scene, (0, 1.3, .8), 8.6, res)
        cam = scene.camera
        cam.location.z += 4.2
        cam.rotation_euler = (Vector((0, 1.3, .8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
        scene.frame_start = scene.frame_end = 0
    else:
        with open(a.choreo, encoding="utf-8") as fh:
            c = json.load(fh)
        gap, lead = c.get("gap", 1.5), c.get("waist_lead", 3)
        end = c.get("end") or max(k["f"] for k in c["A"] + c["B"])
        off = c.get("offset", 0.22) / 2           # sideways, so lead legs pass each other
        A, B = Fighter("A", c["A"], -gap / 2, 1, off), Fighter("B", c["B"], gap / 2, -1, -off)
        pa, pb = Puppet(scene, "A", (.50, .50, .52)), Puppet(scene, "B", (.08, .15, .36))
        misses = {}
        for f in range(0, end + 1):
            A.body(f, lead)
            B.body(f, lead)
            for x in (A, B):                      # provisional wrists, used by opp:wrist targets
                for s in "LR":
                    x.J.setdefault("wrist_" + s, x.J["chest"].copy())
            for _ in range(4):
                misses_f = {}
                A.limbs(B, f, misses_f)
                B.limbs(A, f, misses_f)
            misses.update(misses_f)
            pa.pose(A.J, f)
            pb.pose(B.J, f)
        for (n, f, s), m in sorted(misses.items()):
            print(f"MISS fighter {n} frame {f} {s}: {m * 100:.0f} cm short")
        print(f"Baked {end + 1} frames, {len(misses)} missed targets")
        scene.frame_start, scene.frame_end = 0, end
        scene.render.fps = c.get("fps", 24)
        stage(scene, (0, 0, .95), 3.6, res)

    if a.save:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "previz.blend"))
    if a.render:
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(out, "frame_")
        bpy.ops.render.render(animation=True, scene=scene.name)


main()
