"""Dựng các khung film-submarine 3D. blender -b -P tools/blender/sub3d_render.py -- <plan.json> <thư mục ra> [--idx 12,40] [--range a b] [--samples N] [--w 540 --h 960] [--force]"""
import json, math, sys, time
from pathlib import Path
ROOT = Path("D:/Projects/VIDEOS-2D-ANIMATION"); sys.path.insert(0, str(ROOT / "tools/blender"))
import bpy
from mathutils import Vector
import sbl, sub3d, sub3d_sets
argv = sys.argv[sys.argv.index("--") + 1:]
plan = json.loads(Path(argv[0]).read_text(encoding="utf-8")); OUT = Path(argv[1]); OUT.mkdir(parents=True, exist_ok=True)
def opt(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
idx = set(int(x) for x in opt("--idx").split(",")) if opt("--idx") else None
rng = (int(opt("--range")), int(argv[argv.index("--range") + 2])) if "--range" in argv else None
SAMPLES = int(opt("--samples", 32)); RW = int(opt("--w", 540)); RH = int(opt("--h", 960)); FORCE = "--force" in argv
frames = [f for f in plan if (idx is None or f["idx"] in idx) and (rng is None or rng[0] <= f["idx"] < rng[1])]
if not FORCE: frames = [f for f in frames if not (OUT / f"f{f['idx']:05d}.png").exists()]
print("sẽ dựng", len(frames), "khung", flush=True)
def key_of(f): return (f["scene"], f["set"], json.dumps(f["setargs"], sort_keys=True))
def look_at(obj, target, up="Y"): obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", up).to_euler()

def make_prop(kind):
    """Đạo cụ theo bản gốc. Cờ-lê ống: cán be + tay nắm đỏ dưới, đầu xám-be có hàm khía. Búa: đầu ĐEN (mặt trên có vệt sáng) trên cán gỗ nâu."""
    T = sbl.mat_toon
    if kind == "wrench":
        sh = sbl.cyl("wr_sh", .020, .34, (0, 0, .17), mat=T("wr_s", (.86, .80, .62), rim=None)); sbl.outline(sh, .006)
        gr = sbl.cyl("wr_gr", .030, .12, (0, 0, .07), mat=T("wr_g", (.78, .08, .06), rim=None)); sbl.outline(gr, .006)
        hd = sbl.box("wr_head", (.11, .05, .10), (0, 0, .37), mat=T("wr_hm", (.70, .66, .55), rim=None)); sbl.outline(hd, .006)
        jw = sbl.box("wr_jaw", (.045, .055, .05), (.035, 0, .41), mat=T("wr_jm", (.10, .10, .11), rim=None)); sbl.outline(jw, .003); return [sh, gr, hd, jw]
    h = sbl.cyl("hm_h", .018, .30, (0, 0, .15), mat=T("hm_m", (.50, .30, .12), rim=None)); sbl.outline(h, .006)
    hd = sbl.box("hm_head", (.15, .07, .075), (0, 0, .31), mat=T("hm_hm", (.05, .05, .06), rim=None)); sbl.outline(hd, .006)
    tp = sbl.box("hm_top", (.13, .072, .018), (0, 0, .345), mat=T("hm_tm", (.38, .38, .42), rim=None)); return [h, hd, tp]

def build_shot(f0, group):
    sbl.reset(); sbl.setup_render(RW, RH, samples=SAMPLES, exposure=0.0)
    info = sub3d_sets.BUILD[f0["set"]](**f0["setargs"])
    uids = {}
    for f in group:
        for a in f["actors"]:
            if a["uid"] not in uids: uids[a["uid"]] = a
    actors = {}; props = {}
    for uid, a in uids.items():
        actors[uid] = sub3d.Actor(a["name"], D=.30, uid=uid, face_tex=a["face"])
        if a.get("prop"): props[uid] = (a["prop"], make_prop(a["prop"]))
    cam = sbl.camera((0, 0, 1.5), (0, 5, 1.5), lens=f0["lens"], focus=(0, 3, 1.5), fstop=(3.2 if f0["set"] in ("duoinuoc", "votau", "vanphong") else min(f0["fstop"], 1.3))); cam.rotation_euler = (math.pi / 2, 0, 0)
    key = sbl.light("AREA", (0, 0, 0), f0["keyE"] * .30, tuple(f0["keyc"]), 1.2); rim = sbl.light("AREA", (0, 0, 0), f0["rimE"] * .5, tuple(f0["rimc"]), 1.0)
    return info, actors, props, cam, key, rim

cur = None; t0 = time.time(); n = 0
for f in frames:
    k = key_of(f)
    if cur != k:
        grp = [g for g in plan if key_of(g) == k]; state = build_shot(f, grp); cur = k
    info, actors, props, cam, key, rim = state
    sc = bpy.context.scene; sc.frame_set(1)
    if "ram" in info and "ram_x" in f["extra"]: info["ram"].location.x = f["extra"]["ram_x"]
    present = {a["uid"] for a in f["actors"]}; main = None
    for uid, ac in actors.items(): ac.hide(uid not in present)
    for uid, (kind, objs) in props.items():
        for o in objs: o.hide_render = uid not in present; o.hide_viewport = uid not in present
    for a in f["actors"]:
        ac = actors[a["uid"]]
        ac.set_face(a["face"]); ac.pose(pos=a["pos"], yaw=a["yaw"], lean=a.get("lean", 0), bob=a.get("bob", 0), head_yaw=a.get("head_yaw", 0), head_pitch=a.get("head_pitch", 0), head_roll=a.get("head_roll", 0), arm_l=a.get("arm_l"), arm_r=a.get("arm_r"), foot_l=a.get("foot_l"), foot_r=a.get("foot_r"))
        if a.get("prop") and a["uid"] in props:
            side = "arm_l" if a.get("arm_l") is not None and a["prop"] == "wrench" else "arm_r"; hl = ac.hand_local[side]; yaw = a["yaw"]
            hw = Vector(a["pos"]) + Vector((hl.x * math.cos(yaw) - hl.y * math.sin(yaw), hl.x * math.sin(yaw) + hl.y * math.cos(yaw), hl.z))
            for o in props[a["uid"]][1]:
                if not hasattr(o, "_base"): pass
            kind, objs = props[a["uid"]]; off = {"wrench": (.0, -.01, -.15), "hammer": (0, -.01, -.07)}[kind]
            for o in objs:
                if "_rel" not in o: o["_rel"] = tuple(o.location)
                r = o["_rel"]; o.location = (hw.x + off[0] + r[0], hw.y + off[1], hw.z + off[2] + r[2])
        if main is None: main = a
    cx, cy, cz = f["cam"]; j = f["shake"]; tt = f["t"]
    cam.location = (cx + .004 * math.sin(tt * 1.7) + j * .01 * math.sin(tt * 61), cy, cz + .004 * math.sin(tt * 1.3 + 1) + j * .01 * math.sin(tt * 53 + 2)); cam.rotation_euler = (math.pi / 2 + .004 * math.sin(tt * 1.1) + j * .004 * math.sin(tt * 47), 0, .004 * math.sin(tt * .9))
    cam.data.dof.focus_distance = max(.3, f["focus"])
    pt = f.get("pitch", 0.0)                                                            # nghiêng máy nhìn xuống: nâng máy để chủ thể giữ nguyên vị trí trên khung
    if pt: cam.location.z += f["focus"] * math.tan(pt); cam.rotation_euler[0] -= pt
    tgt = Vector(main["pos"]) + Vector((0, 0, 1.37)) if main else Vector((cx, cy + 3, cz))
    key.location = tgt + Vector(f["key"]) * (1.0); look_at(key, tgt); rim.location = tgt + Vector((1.3, 1.6, 1.0)); look_at(rim, tgt)
    p = OUT / f"f{f['idx']:05d}.png"; sbl.render(p); n += 1
    if n % 10 == 0: print(f"{n}/{len(frames)} khung, {(time.time() - t0) / n:.1f}s/khung", flush=True)
print("xong", n, "khung", round(time.time() - t0), "s")
