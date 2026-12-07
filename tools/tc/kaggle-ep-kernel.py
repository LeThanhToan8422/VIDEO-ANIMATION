# Mã chạy TRONG kernel Kaggle cho CẢ LÔ shot (tools/tc/kaggle-ep.py ghép đầu file: PAYLOAD, EP, ORI, RES, JOBS=[[pN, shot, số khung]], BUDGET giây). Không chạy trực tiếp trên máy.
import base64, io, os, shutil, subprocess, sys, time, zipfile, glob
T0 = time.time()
def sh(c, **k):
    print("$", c[:400], flush=True); r = subprocess.run(c, shell=True, executable="/bin/bash", **k); print("-> exit", r.returncode, round(time.time() - T0), "s", flush=True); return r.returncode
def out(c): return subprocess.run(c, shell=True, executable="/bin/bash", capture_output=True, text=True).stdout.strip()
zipfile.ZipFile(io.BytesIO(base64.b64decode(PAYLOAD))).extractall("/kaggle/working/proj")
sh("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; echo CAPS=$NVIDIA_DRIVER_CAPABILITIES; ls -la /dev/nvidia* /dev/dri 2>&1 | head; head -2 /proc/driver/nvidia/version")
sh("apt-get update -qq && apt-get install -y -qq xvfb xserver-xorg-core x11-utils libxi6 libxrender1 libxxf86vm1 libxfixes3 libxkbcommon0 libgl1 libegl1 libsm6 libgomp1 libxext6 fonts-dejavu-core mesa-utils 2>&1 | tail -2")
sh("cd /kaggle/working && wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz && tar xf blender-4.2.3-linux-x64.tar.xz && rm blender-4.2.3-linux-x64.tar.xz")
P = "/kaggle/working/proj"; DISP = None
sh(f"sed -i 's#C:/Windows/Fonts/arialbd.ttf#/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf#' {P}/tools/blender/tc_core.py")
GL = True
for _p in sorted({j[0] for j in JOBS}): os.makedirs(f"{P}/out/{_p}", exist_ok=True); sh(f"cp {P}/dur/{_p}/dur.json {P}/out/{_p}/dur.json")
if GL:   # thử dùng GPU để vẽ OpenGL: tải đúng bản driver NVIDIA, lấy thư viện đồ họa + Xorg ảo (chỉ thử 1 lần, thất bại thì rơi về CPU và in lỗi)
    V = out("nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -1"); print("DRIVER", V, flush=True)
    ok = sh(f"cd /kaggle/working && (timeout 240 wget -q -T 30 -t 2 https://download.nvidia.com/XFree86/Linux-x86_64/{V}/NVIDIA-Linux-x86_64-{V}.run || timeout 240 wget -q -T 30 -t 2 https://us.download.nvidia.com/tesla/{V}/NVIDIA-Linux-x86_64-{V}.run) && ls -la NVIDIA-Linux-x86_64-{V}.run") == 0
    print("TAI_DRIVER", "OK" if ok else "KHONG TAI DUOC (phiên bản không có trên máy chủ NVIDIA)", flush=True)
    if ok:
        sh(f"cd /kaggle/working && sh NVIDIA-Linux-x86_64-{V}.run -x > /dev/null 2>&1; ls NVIDIA-Linux-x86_64-{V} | grep -E 'GLX|EGL|glcore|eglcore|glsi|nvidia_drv|glxserver|10_nvidia' | head -20")
        D = f"/kaggle/working/NVIDIA-Linux-x86_64-{V}"; Lb = "/usr/lib/x86_64-linux-gnu"
        sh(f"cd {D} && for f in libGLX_nvidia libEGL_nvidia libnvidia-glcore libnvidia-eglcore libnvidia-glsi libnvidia-tls libnvidia-glvkspirv libnvidia-gpucomp libnvidia-rtcore libnvidia-allocator libnvidia-nvvm libnvidia-ptxjitcompiler; do [ -f $f.so.{V} ] && cp $f.so.{V} {Lb}/; done; ln -sf {Lb}/libGLX_nvidia.so.{V} {Lb}/libGLX_nvidia.so.0; ln -sf {Lb}/libEGL_nvidia.so.{V} {Lb}/libEGL_nvidia.so.0; mkdir -p /usr/share/glvnd/egl_vendor.d /usr/lib/xorg/modules/drivers /usr/lib/xorg/modules/extensions /etc/X11; cp 10_nvidia.json /usr/share/glvnd/egl_vendor.d/; cp nvidia_drv.so /usr/lib/xorg/modules/drivers/; cp libglxserver_nvidia.so.{V} /usr/lib/xorg/modules/extensions/; ln -sf libglxserver_nvidia.so.{V} /usr/lib/xorg/modules/extensions/libglxserver_nvidia.so; ldconfig")
        pb = out("nvidia-smi --query-gpu=pci.bus_id --format=csv,noheader | head -1").split(":")   # 00000000:00:04.0
        bus = "PCI:%d:%d:0" % (int(pb[1], 16), int(pb[2].split(".")[0], 16)) if len(pb) >= 3 else "PCI:0:4:0"; print("BUSID", bus, flush=True)
        open("/etc/X11/xorg-nv.conf", "w").write('Section "ServerLayout"\n Identifier "L"\n Screen 0 "S"\nEndSection\nSection "Device"\n Identifier "D"\n Driver "nvidia"\n BusID "%s"\n Option "AllowEmptyInitialConfiguration" "True"\nEndSection\nSection "Screen"\n Identifier "S"\n Device "D"\n DefaultDepth 24\n SubSection "Display"\n  Virtual 1280 1024\n  Depth 24\n EndSubSection\nEndSection\n' % bus)
        subprocess.Popen("Xorg :1 -config /etc/X11/xorg-nv.conf -noreset -novtswitch -sharevts +extension GLX -logfile /kaggle/working/xorg.log > /kaggle/working/xorg.out 2>&1", shell=True, executable="/bin/bash"); time.sleep(8)
        sh("tail -25 /kaggle/working/xorg.log | cut -c1-200; cat /kaggle/working/xorg.out | tail -5; DISPLAY=:1 glxinfo -B 2>&1 | head -14")
        r = out("DISPLAY=:1 glxinfo -B 2>&1 | grep -i 'OpenGL renderer'")
        if "NVIDIA" in r or "Tesla" in r: DISP = ":1"
        print("GL_RESULT", r or "không có renderer", "=> DISPLAY", DISP, flush=True)
if not DISP: print("KHONG BAT DUOC GPU OpenGL -> DUNG (khong render bang CPU)", flush=True); sys.exit(1)   # tải driver NVIDIA có lần mất 74 phút (7/12): giờ có timeout 240 s mỗi nguồn, hỏng thì dừng ngay
mon = subprocess.Popen("for i in $(seq 1 1500); do date +%T; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; sleep 30; done > /kaggle/working/diag.log 2>&1", shell=True, executable="/bin/bash")
B = "/kaggle/working/blender-4.2.3-linux-x64/blender"; pre = f"DISPLAY={DISP} __GLX_VENDOR_LIBRARY_NAME=nvidia" if DISP else "xvfb-run -a -s '-screen 0 1280x1024x24'"
print("BO VE:", "NVIDIA GPU" if DISP else "Mesa CPU (KHONG DUNG GPU!)", flush=True)
O = "/kaggle/working/out"; os.makedirs(O, exist_ok=True); KQ = []
for part, shot, exp in JOBS:
    if time.time() - T0 + 60 + exp * 1.3 > BUDGET: KQ.append(f"BO QUA {part}/{shot} (het gio)"); print(KQ[-1], flush=True); continue
    env = f"WT_ROOT={P} TC_EP={EP} TC_SHOT={shot} TC_RES={RES} TC_SAMPLES=12 TC_WSCALE=" + ("2" if ORI == "ngang" else "1"); lg = f"{O}/{part}-{shot}.log"; t = time.time()
    shutil.rmtree(f"{P}/out/{part}/frames-{shot}", ignore_errors=True)
    sh(f"cd {P} && {env} {pre} timeout {exp * 4 + 600} {B} -b -P tools/blender/{EP}/{part}.py -- {P}/out/{part} > {lg} 2>&1")
    got = int(out(f"grep -a -c '^Time:' {lg}") or 0); bad = out(f"grep -a -c 'No space left' {lg}") not in ("", "0")
    mp = glob.glob(f"{P}/out/{part}/frames-{shot}/f_*.mp4")
    ok = got == exp and mp and not bad
    KQ.append(f"{'OK ' if ok else 'LOI'} {part}/{shot}: {got}/{exp} khung, {round(time.time() - t)} s, mp4 {os.path.getsize(mp[0]) // 1024 if mp else 0} KB")
    print("KET QUA", KQ[-1], flush=True)
    if mp:
        d = f"{O}/{ORI}/{part}/frames-{shot}"; os.makedirs(d, exist_ok=True); shutil.copy(mp[0], d)
        shutil.rmtree(f"{P}/out/{part}/frames-{shot}", ignore_errors=True)
mon.terminate(); open(f"{O}/KET-QUA.txt", "w").write(chr(10).join(KQ) + chr(10))
print("=== TONG KET ===" + chr(10) + chr(10).join(KQ), flush=True)
for d in ["/kaggle/working/blender-4.2.3-linux-x64", P] + glob.glob("/kaggle/working/NVIDIA-Linux-*"): shutil.rmtree(d, ignore_errors=True)
for f in glob.glob("/kaggle/working/NVIDIA-Linux-*.run"): os.remove(f)
print("ALL DONE", round(time.time() - T0), "s", flush=True)
