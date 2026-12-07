# Mã chạy TRONG kernel Kaggle: thử Cycles (GPU CUDA) cho cùng shot. Ghép đầu file bởi kaggle-blender.py (PAYLOAD, EP, PART, SHOT, NF, RES, STILL, GL). Không chạy trên máy.
import base64, io, os, shutil, subprocess, time, zipfile, glob
T0 = time.time()
def sh(c, **k):
    print("$", c[:300], flush=True); r = subprocess.run(c, shell=True, executable="/bin/bash", **k); print("-> exit", r.returncode, round(time.time() - T0), "s", flush=True); return r.returncode
zipfile.ZipFile(io.BytesIO(base64.b64decode(PAYLOAD))).extractall("/kaggle/working/proj")
sh("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader")
sh("apt-get update -qq && apt-get install -y -qq xvfb libxi6 libxrender1 libxxf86vm1 libxfixes3 libxkbcommon0 libgl1 libegl1 libsm6 libgomp1 libxext6 fonts-dejavu-core 2>&1 | tail -1")
sh("cd /kaggle/working && wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf blender-4.2.3-linux-x64.tar.xz && rm blender-4.2.3-linux-x64.tar.xz")
P = "/kaggle/working/proj"; B = "/kaggle/working/blender-4.2.3-linux-x64/blender"
tc = open(f"{P}/tools/blender/tc_core.py", encoding="utf-8").read().replace("C:/Windows/Fonts/arialbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
tc = tc.replace("def stills(spec):", "def stills(spec):\n    _cyc()", 1) + '''
def _cyc():
    """Cycles trên GPU CUDA; TC_CYCLES=fix: thay chuỗi ShaderToRGB (chỉ EEVEE có) bằng Diffuse BSDF thường để Cycles vẽ được"""
    import bpy
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "GPU"; c.samples = int(os.environ.get("CY_SAMPLES", "32")); c.use_denoising = True
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "CUDA"; pr.get_devices()
    for d in pr.devices: d.use = (d.type == "CUDA")
    print("CYCLES_DEVICES", [(d.name, d.type, d.use) for d in pr.devices], flush=True)
    if os.environ.get("TC_CYCLES") == "fix":
        n = 0
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            nt = m.node_tree; s2r = [x for x in nt.nodes if x.bl_idname == "ShaderNodeShaderToRGB"]; out = [x for x in nt.nodes if x.bl_idname == "ShaderNodeOutputMaterial"]; dif = [x for x in nt.nodes if x.bl_idname == "ShaderNodeBsdfDiffuse"]
            if s2r and out and dif: nt.links.new(dif[0].outputs["BSDF"], out[0].inputs["Surface"]); n += 1
        print("CYCLES_FIX materials", n, flush=True)
'''
open(f"{P}/tools/blender/tc_core.py", "w", encoding="utf-8").write(tc)
os.makedirs(f"{P}/out/{PART}", exist_ok=True); sh(f"cp {P}/dur/{PART}/dur.json {P}/out/{PART}/dur.json")
env = f"WT_ROOT={P} TC_EP={EP} TC_SHOT={SHOT} TC_RES={RES} TC_SAMPLES=12 TC_STILL={STILL or '40%'}"
for mode in ("raw", "fix"):
    t = time.time(); os.makedirs(f"/kaggle/working/out/{mode}", exist_ok=True)
    sh(f"cd {P} && {env} TC_CYCLES={mode} TC_STILLDIR=/kaggle/working/out/{mode} timeout 600 xvfb-run -a {B} -b -P tools/blender/{EP}/{PART}.py -- {P}/out/{PART} > /kaggle/working/render-{mode}.log 2>&1; grep -a -E 'CYCLES|Saving|Error|Traceback' /kaggle/working/render-{mode}.log | head; tail -3 /kaggle/working/render-{mode}.log")
    print("GIAY", mode, round(time.time() - t), flush=True)
sh("cp /kaggle/working/render-*.log /kaggle/working/out/ 2>/dev/null; ls -la /kaggle/working/out/*")
for d in ["/kaggle/working/blender-4.2.3-linux-x64", P]: shutil.rmtree(d, ignore_errors=True)
print("ALL DONE", round(time.time() - T0), "s", flush=True)
