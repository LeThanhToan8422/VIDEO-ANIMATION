"""Dựng output/lora-data-tn (BẢN TỰ NHIÊN cho LoRA giọng): lấy clip gốc Gemini chưa ×1.12/+2st từ .cache/lora-ck/raw (chỉ có ở máy này), câu cảm xúc cm_/c31_ nhân đôi (_b). Chạy bằng .venv-tts/Scripts/python."""
import shutil,sys,soundfile as sf
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
B=Path(__file__).resolve().parent.parent; R=B/".cache/lora-ck/raw"; S=B/"output/lora-data"; O=B/"output/lora-data-tn"; shutil.rmtree(O,ignore_errors=True); (O/"raw_audio").mkdir(parents=True)
meta={l.split("|",1)[0]:l.rstrip("\n").split("|",1)[1] for l in (S/"metadata.csv").read_text(encoding="utf-8").splitlines() if "|" in l}
rows=[]; tot=0
for f in sorted(R.glob("*.wav")):
    if f.name not in meta: continue
    shutil.copy(f,O/"raw_audio"/f.name); rows.append((f.name,meta[f.name])); d=sf.info(f).duration; tot+=d
    if f.name.startswith(("cm_","c31_")):
        b=f.name.replace(".wav","_b.wav"); shutil.copy(f,O/"raw_audio"/b); rows.append((b,meta[f.name])); tot+=d
(O/"metadata.csv").write_text("\n".join(f"{a}|{b}" for a,b in rows)+"\n",encoding="utf-8")
print(len(rows),"hàng,",round(tot/60,1),"phút; có ck_ep01_034:",(O/"raw_audio/ck_ep01_034.wav").exists())
