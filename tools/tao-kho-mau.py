"""Tạo KHO MẪU CẢM XÚC bằng Gemini cho tools/doc-vieneu.py: mỗi giọng × mỗi cảm xúc × 2 phiên bản, diễn quá đà kiểu hoạt hình hài,
GIỮ NGUYÊN khoảng ngừng (không ép im lặng như dữ liệu huấn luyện) để VieNeu nhái đúng nhịp.

Dùng:  .venv-tts/Scripts/python tools/tao-kho-mau.py [nu nam dan] [--lam-lai]
Ra:    episodes/kho-mau-cam-xuc-2/<giọng>/<cảm xúc>-<1|2>.wav   (đã có thì bỏ qua, trừ --lam-lai)
"""
import importlib.util, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("tg", ROOT / "tools" / "tao-giong.py"); tg = importlib.util.module_from_spec(spec); spec.loader.exec_module(tg)
OUT = ROOT / "episodes" / "kho-mau-cam-xuc-2"
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]

VOICES = {
    "nu": ("Aoede", "a lively young Vietnamese woman in a comedy cartoon"),
    "nam": ("Puck", "a goofy young Vietnamese guy in a comedy cartoon"),
    "dan": ("Charon", "a dry, deadpan male Vietnamese narrator of a comedy cartoon"),
}
# cảm xúc → (chỉ dẫn diễn, 2 câu mẫu)
EMO = {
    "neutral": ("natural, casual, relaxed conversation",
                ["Ừ, để mình xem đã, chắc là còn trong tủ ấy.", "Hôm nay trời cũng được, mình ra ngoài một lát nhé."]),
    "HET": ("SCREAMING in total panic, completely losing it, voice cracking, way over the top like a cartoon",
            ["CÁI GÌ CƠ?! KHÔNG! KHÔNG ĐƯỢC ĐÂU!", "CỨU VỚI! NÓ BAY VỀ PHÍA EM KÌA!"]),
    "THITHAM": ("whispering very quietly and breathily, scared and secretive, like someone might hear",
                ["Suỵt... nhỏ thôi... hình như có ai ngoài cửa...", "Đừng nói to... nó đang ngủ đấy..."]),
    "bored": ("flat, slow, deadpan, totally unimpressed, zero energy, long sigh",
              ["Ừ. Hay lắm. Lần thứ năm trong tuần rồi đấy.", "Thế à. Tuyệt vời. Đúng thứ tôi đang cần."]),
    "smug": ("smug and teasing, very pleased with yourself, a little chuckle, drawn out words",
             ["Hừm... thấy chưa, tôi đã bảo rồi mà.", "Ôi dào, chuyện nhỏ thôi, ai bảo tôi giỏi quá cơ."]),
    "embarrassed": ("embarrassed and awkward, nervous little laugh, trailing off, cringing",
                    ["À... ờ... cái đó... không phải như anh nghĩ đâu... hì hì...", "Thôi chết... mình nói to quá à..."]),
    "confused": ("very puzzled, rising questioning tone, slow, really not getting it",
                 ["Khoan đã... sao cái dép lại ở trong tủ lạnh?", "Hả? Ý cậu là... cái gì cơ?"]),
    "nervous": ("nervous and stammering, hesitant, voice shaking slightly, speaking in fits and starts",
                ["D-dạ... em... em chỉ định hỏi một chút thôi ạ...", "Ơ... không sao đâu... chắc là... không sao đâu..."]),
    "happy": ("bright, bubbly and cheerful, big smile in the voice",
              ["Ôi vui quá! Hôm nay được nghỉ cả ngày luôn!", "Tuyệt! Cuối cùng cũng làm xong rồi!"]),
    "laugh": ("laughing hard while talking, can't stop giggling, words broken by laughter",
              ["Ha ha ha... trời ơi... cậu nhìn cái mặt kìa... ha ha!", "Hí hí... thôi... đừng làm tớ cười nữa... đau bụng quá!"]),
    "surprised": ("shocked and amazed, sharp gasp, high pitch",
                  ["Ơ! Thật á?! Không thể nào!", "Trời đất ơi! Cái gì thế này?!"]),
    "sad": ("whiny, sulky, overdramatic fake sadness, almost crying, comedic",
            ["Huhu... sao ai cũng bỏ em lại vậy...", "Hết rồi... miếng bánh cuối cùng... hết thật rồi..."]),
    "angry": ("exasperated and fuming, losing patience, loud and sharp but not screaming",
              ["Trời ơi! Tôi đã nói bao nhiêu lần rồi hả?!", "Thôi đủ rồi đấy! Ra ngoài ngay cho tôi!"]),
    "sleepy": ("sleepy, yawning in the middle, mumbling, half awake, very slow",
               ["Ưm... mấy giờ rồi... cho ngủ thêm năm phút nữa...", "Hả... ai gọi đấy... oáp... mai nói tiếp đi..."]),
    "starry": ("gushing, super excited, dreamy, voice going up and up",
               ["Trời ơi đẹp quá! Mình muốn cái này, muốn lắm luôn!", "Thật hả?! Thần tượng của mình đến đây á?!"]),
}


def rms(pcm):
    import array, math
    a = array.array("h", pcm)
    return math.sqrt(sum(x * x for x in a) / max(len(a), 1)) / 32768


def one(vk, emo, models):
    gv, who = VOICES[vk]
    note, texts = EMO[emo]
    # dùng đúng khung prompt của tao-giong.py (prompt tự do → Gemini đọc luôn cả phần hướng dẫn)
    role = {"style": f"You are {who}. Natural northern Vietnamese accent, never robotic. Keep natural pauses for '...'. "
                     f"Perform every line exaggerated like a cartoon: {note}."}
    loud = 1 if emo == "HET" else -1 if emo == "THITHAM" else 0
    prompt = tg.gemini_prompt(role, [{"expr": None, "loud": loud, "text": t} for t in texts])
    while models:
        try:
            raw = tg.gemini_synth(prompt, gv, models[0]); break
        except tg.DailyQuota:
            print(f"  ⛔ {models[0]} hết lượt mọi key → model sau", flush=True); models.pop(0)
        except Exception as e:
            print(f"  ⛔ {vk}/{emo}: {str(e)[:120]}", flush=True); return 0
    else:
        return -1
    pcm = tg.normalize(raw)
    cuts, warn = tg.split_points(pcm, texts)
    b = [0.0] + cuts + [len(pcm) / 2 / tg.SR]
    ok = 0
    for k in range(2):
        seg = tg.fade(pcm[int(b[k] * tg.SR) * 2:int(b[k + 1] * tg.SR) * 2])
        dur, r = len(seg) / 2 / tg.SR, rms(seg)
        if r < 0.02 or not 1.0 <= dur <= 10:
            print(f"  ✗ {vk}/{emo}-{k + 1} {dur:.1f}s rms {r:.3f} bỏ", flush=True); continue
        tg.wav_write(OUT / vk / f"{emo}-{k + 1}.wav", seg); ok += 1
        print(f"  ✔ {vk}/{emo}-{k + 1} {dur:.1f}s {texts[k][:40]}", flush=True)
    return ok


def main():
    vks = [a for a in sys.argv[1:] if not a.startswith("--")] or list(VOICES)
    redo, models = "--lam-lai" in sys.argv, [m for m in MODELS if tg.live_keys(m)]
    for vk in vks:
        (OUT / vk).mkdir(parents=True, exist_ok=True)
        for emo in EMO:
            if not redo and all((OUT / vk / f"{emo}-{k}.wav").exists() for k in (1, 2)): continue
            if one(vk, emo, models) < 0: print("⛔ hết lượt mọi model — dừng"); return
            time.sleep(2)
    print("DONE")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
