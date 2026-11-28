"""Nghe lại file giọng bằng Gemini (chép ra chữ) để bắt lỗi đọc lẫn chỉ đạo / lặp câu.
Dùng: nghe-lai.py <tập> <số câu,...>   (vd: nghe-lai.py thu-giong-dotpha 1,7,9)"""
import base64, json, sys, urllib.request, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("tg", ROOT / "tools" / "tao-giong.py"); tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-flash-latest"]


def transcribe(wav: Path):
    audio = base64.b64encode(wav.read_bytes()).decode()
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": audio}},
                                    {"text": "Chép lại CHÍNH XÁC từng chữ được nói trong đoạn âm thanh này (kể cả tiếng Anh nếu có). Chỉ trả về văn bản, không giải thích."}]}],
            "generationConfig": {"temperature": 0}}
    last = None
    for k in tg.keys():
        for m in MODELS:
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                                             data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": k})
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"].strip()
            except Exception as e:
                last = e
    return f"(lỗi: {last})"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ep, ids = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    for i in ids:
        print(f"{i:03d}:", transcribe(ROOT / "episodes" / ep / "voice" / f"{i:03d}.wav"), flush=True)
