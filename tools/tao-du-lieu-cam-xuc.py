"""Tạo DỮ LIỆU LoRA đa cảm xúc bằng giọng gốc bản 3 (Gemini 3.8, Fenrir) rồi nâng tông như kênh (×1.12, +2 nửa cung).
Mỗi lần chỉ đọc MỘT câu, nghe lại bằng Gemini để đối chiếu lời (lệch → đọc lại), hết lượt mọi key thì dừng êm; chạy lại hôm sau sẽ làm tiếp.
  .venv-tts/Scripts/python tools/tao-du-lieu-cam-xuc.py [cảm_xúc ...] [--toi-da N]
Ra:  output/lora-data/raw_audio/cx_<cảm xúc>_<nn>.wav + dòng trong metadata.csv   (bản chưa nâng tông: .cache/lora-cx/raw/)
Rồi huấn luyện lại: python tools/lora-kaggle.py push output/lora-data --epochs N"""
import difflib, importlib.util, re, sys, time
from pathlib import Path
import numpy as np, soundfile as sf

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
def load(name, f):
    s = importlib.util.spec_from_file_location(name, ROOT / "tools" / f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
tg, nl, ts = load("tg", "tao-giong.py"), load("nl", "nghe-lai.py"), load("ts", "tang-toc.py")
OUT, RAW = ROOT / "output" / "lora-data", ROOT / ".cache" / "lora-cx" / "raw"
RAW.mkdir(parents=True, exist_ok=True); (OUT / "raw_audio").mkdir(parents=True, exist_ok=True)
MODEL, VOICE = "gemini-3.8-flash-tts", "Fenrir"
STYLE = "You are a hyper-dynamic Vietnamese YouTuber comedy storyteller with a deep male voice: big pitch swoops, hitting key words, sudden shouts, flat deadpan punchlines, natural northern Vietnamese accent"

# cảm xúc → (cách diễn tiếng Anh, hệ số to/nhỏ, các câu — đời thường, không dính tập nào)
EMO = {
    "binh-thuong": ("casual and relaxed, chatty", 0, [
        "Sáng nay mình dậy muộn, vội quá nên mặc nhầm áo của em trai.",
        "Hôm qua đi chợ, mua có ba quả cà chua mà bà bán hàng nói cả buổi.",
        "Cái xe này của ông nội, chạy được hai chục năm rồi vẫn nổ máy ngon lành.",
        "Mình đang tính cuối tuần rủ cả nhóm đi ăn phở, ai đi thì giơ tay.",
        "Nhà hàng xóm nuôi con chó, sáng nào cũng ra cổng sủa đúng sáu giờ."]),
    "vui": ("bright, bubbly, big smile in the voice", 0, [
        "Trời ơi hôm nay được điểm mười môn toán, vui quá đi mất!",
        "Mẹ vừa báo cuối tuần cả nhà đi biển, mình nhảy cẫng lên luôn!",
        "Cuối cùng cũng nhận được lương, tối nay cả lớp ăn lẩu nhé!",
        "Tuyệt vời, hôm nay trời đẹp, đồ ăn ngon, lại còn được nghỉ nữa!",
        "Cậu thắng giải nhất thật á? Giỏi quá, chúc mừng cậu nhiều nhé!"]),
    "cuoi": ("laughing while talking, words broken up by giggles", 0, [
        "Ha ha ha, tớ nhớ ra rồi, cái mặt của ông ấy lúc ngã xuống ao, buồn cười chết mất!",
        "Hí hí, thôi đừng kể nữa, tớ cười đau cả bụng rồi đây này!",
        "Ha ha, ai mà ngờ ông bảo vệ lại chạy nhanh hơn cả con chó chứ!",
        "Trời ơi, nghĩ lại cảnh đó là tớ lại phì cười, không nhịn được luôn!",
        "Ha ha ha, cậu mặc ngược áo cả ngày mà không ai dám nói à?"]),
    "het": ("screaming in total panic, voice cracking, over the top like a cartoon", 1, [
        "Cháy rồi! Chạy đi! Chạy mau lên mọi người ơi!",
        "Không không không! Đừng có đụng vào cái nút đỏ đó!",
        "Cứu với! Có con gián bay vào mặt tôi rồi!",
        "Trời ơi quên mang ví rồi! Xe buýt chạy mất rồi!",
        "Đứng lại! Trả cái bánh của tôi lại đây!"]),
    "thi-tham": ("whispering very quietly and breathily, secretive", -1, [
        "Suỵt, nhỏ thôi, hình như có ai đang đứng ngoài cửa đấy.",
        "Đừng nói to, bà đang ngủ trưa, đánh thức bà là toang cả nhà.",
        "Nghe này, tớ bật mí cho cậu một bí mật nhưng không được kể ai đâu nhé.",
        "Từ từ thôi, nhón chân vào, đừng để cái sàn nhà kêu cọt kẹt.",
        "Im lặng nào, thầy giáo đang đi ngang qua cửa sổ kìa."]),
    "gian": ("exasperated and fuming, losing patience, loud and sharp", 1, [
        "Tôi đã nói bao nhiêu lần là đừng để quần áo bẩn lên ghế rồi hả?",
        "Thôi đủ rồi đấy, ra khỏi bếp ngay cho tôi!",
        "Ai ăn mất hộp sữa chua của tôi? Khai ra mau, đừng để tôi tìm ra!",
        "Cậu lại đến muộn nữa à? Lần này tôi không tha đâu đấy!",
        "Làm ăn kiểu gì mà cái nồi cháy đen thế này hả trời!"]),
    "chan": ("flat, slow, deadpan, totally unimpressed, a long sigh", 0, [
        "Ừ, hay lắm. Lần thứ năm trong tuần rồi đấy.",
        "Thế à. Tuyệt vời. Đúng cái thứ mà tôi đang cần nhất.",
        "Lại họp. Lại họp nữa. Chắc đời tôi sinh ra là để đi họp.",
        "Thôi kệ đi, có nói thì cũng chẳng ai nghe đâu.",
        "Hôm nay thứ hai, mà tôi đã thấy mệt như thứ sáu rồi."]),
    "buon": ("sad and quiet, heavy voice, a little wistful", -1, [
        "Hết rồi, miếng bánh cuối cùng cũng hết thật rồi.",
        "Nhà vắng quá, từ ngày con mèo đi, chẳng còn ai chờ mình về nữa.",
        "Mình cứ nghĩ cậu sẽ ở lại, thế mà cậu vẫn đi.",
        "Trời mưa cả ngày, ngồi nhìn ra cửa sổ mà thấy buồn vô cớ.",
        "Ngày xưa ba hay chở mình đi học, giờ nghĩ lại nhớ lắm."]),
    "khoc": ("crying, voice breaking, sniffling, almost sobbing", 0, [
        "Huhu, sao ai cũng bỏ em lại một mình vậy?",
        "Em xin lỗi, em không cố ý làm vỡ đâu, huhu.",
        "Mất hết rồi, cả tháng lương mất sạch trong một buổi chiều, hu hu.",
        "Con chó của em đi lạc rồi, em tìm mãi mà không thấy, huhu.",
        "Sao số tôi khổ thế này, thi trượt rồi, hu hu hu."]),
    "so": ("frightened, breath unsteady, voice trembling", 0, [
        "Có tiếng gì đó trên gác, hình như có ai đang đi lại.",
        "Đ-đừng lại gần, tôi... tôi sợ lắm, làm ơn đi chỗ khác.",
        "Đèn vừa tắt, rồi tự dưng cánh cửa từ từ mở ra.",
        "Tôi nhìn thấy cái bóng đen đó đứng ngay cuối hành lang.",
        "Run quá, chân tôi cứ nhũn ra, không bước nổi nữa."]),
    "ngac-nhien": ("shocked and amazed, sharp gasp, high pitch", 0, [
        "Hả? Thật á? Không thể nào, cậu đùa tớ đấy à?",
        "Trời đất ơi, cái gì thế này? Sao nhà lại biến thành thế này?",
        "Ơ kìa, ông thầy dạy văn mà hát hay như ca sĩ ấy!",
        "Khoan đã, cậu vừa nói là cậu trúng số độc đắc à?",
        "Ôi, sao cái bánh to thế này, ăn sao hết nổi!"]),
    "tu-hao": ("proud and smug, puffed up, drawn-out words", 0, [
        "Hừm, thấy chưa, tôi đã bảo rồi mà, tôi mà ra tay thì không có gì là không làm được.",
        "Ôi dào, chuyện nhỏ thôi, ai bảo tôi giỏi quá cơ.",
        "Cả xóm này ai nấu ăn ngon bằng tôi, cứ hỏi xem.",
        "Đấy, nhìn kỹ đi, cái này là do chính tay tôi làm đấy nhé.",
        "Tôi ấy à, từ bé đã là thần đồng, ai cũng khen mà."]),
    "dac-y": ("teasing and playful, mischievous grin in the voice", 0, [
        "Hê hê, cậu không tìm ra được đâu, tớ giấu kỹ lắm rồi.",
        "Ồ, ai đó vừa bị bắt quả tang ăn vụng kìa nha.",
        "Thôi nào, thú nhận đi, cậu thích bạn ấy chứ gì?",
        "Chờ xem, lát nữa cậu sẽ phải khen tớ hết lời.",
        "Hừ hừ, tôi biết tỏng cậu định làm gì rồi nhé."]),
    "nghi": ("thoughtful, slow, puzzled and thinking aloud", 0, [
        "Khoan đã, sao cái dép lại nằm trong tủ lạnh nhỉ?",
        "Để xem nào, nếu hôm qua mình để ở đây thì bây giờ nó đi đâu?",
        "Hừm, chuyện này nghe có vẻ lạ, cậu kể lại từ đầu xem nào.",
        "Không biết nên đi đường nào, đường tắt thì vắng mà đường lớn thì tắc.",
        "Ý cậu là, tối qua có người vào nhà mà không ai biết sao?"]),
    "boi-roi": ("embarrassed and awkward, nervous little laugh, trailing off", 0, [
        "À, ờ, cái đó, không phải như anh nghĩ đâu, hì hì.",
        "Thôi chết, mình nói to quá à, mọi người nghe hết rồi sao?",
        "Ơ, tại, tại tớ tưởng hôm nay là thứ bảy cơ.",
        "Ha ha, chắc, chắc tại trời nóng nên tớ nhầm thôi mà.",
        "Mình xin lỗi, mình gọi nhầm tên cậu mất rồi."]),
    "run-ray": ("nervous and stammering, hesitant, voice shaking slightly", 0, [
        "D-dạ, em, em chỉ định hỏi một chút thôi ạ.",
        "Ơ, không sao đâu, chắc, chắc là không sao đâu.",
        "Thưa sếp, cái báo cáo đó, em, em chưa làm xong ạ.",
        "Mình, mình hơi hồi hộp, để mình hít thở một chút đã.",
        "Cậu, cậu có thể đứng xa ra một chút được không?"]),
    "buon-ngu": ("sleepy, yawning in the middle, mumbling, half awake", -1, [
        "Ưm, mấy giờ rồi, cho ngủ thêm năm phút nữa.",
        "Hả, ai gọi đấy, oáp, mai nói tiếp đi.",
        "Mắt díp lại rồi, đọc đến trang này là tôi gục mất.",
        "Chăn ấm thế này, ai mà dậy nổi hả trời.",
        "Tối qua xem phim đến ba giờ sáng, giờ tôi như cái xác không hồn."]),
    "quyet-tam": ("firm, determined and urgent, steady and strong", 0, [
        "Được rồi, lần này tôi sẽ không bỏ cuộc nữa.",
        "Dù ai nói gì, tôi vẫn sẽ làm cho bằng được.",
        "Đứng lên nào, chúng ta còn một trận cuối phải thắng.",
        "Tôi đã tập luyện cả năm trời, hôm nay là lúc chứng minh.",
        "Không còn đường lùi nữa, cả đội cùng xông lên!"]),
    "giai-thich": ("explaining clearly, lively storyteller, building up to the punchline", 0, [
        "Chuyện là thế này, hôm qua ông hàng xóm sang mượn cái cưa, mà mượn từ năm ngoái.",
        "Các bạn biết không, trong đời học sinh có ba ngày đáng sợ nhất.",
        "Nói cho dễ hiểu nhé, cái máy này nó chạy bằng cơm, nghĩa là ai ăn no thì nó mới chạy.",
        "Đầu tiên cậu đập trứng, sau đó cậu khuấy đều, cuối cùng thì cậu gọi cứu hỏa.",
        "Tóm lại là cả nhà ai cũng tưởng người kia đã làm, và kết quả là chẳng ai làm cả."]),
    "gat-gong": ("sarcastic and mocking, dry sneer, exaggerated politeness", 0, [
        "Ồ, thế cơ à, cậu giỏi quá nhỉ, chắc tôi phải quỳ xuống cảm ơn cậu mất.",
        "Chà, ý tưởng hay đấy, chỉ tiếc là nó dở hơn cả cái dở.",
        "Đúng rồi, cậu luôn luôn đúng, còn cả thế giới này sai hết.",
        "Tuyệt, thêm một người nữa nghĩ mình là thiên tài.",
        "Ôi trời, tôi run quá, sợ quá đi mất thôi."]),
}



# giọng CHỬI hài, buột miệng kiểu đời thường (theo mẫu người dùng 29/11): oan ức, bực, hoảng, quýnh quáng; thô vừa phải, không xúc phạm thật
CHUI = ("shouting an angry curse at full volume, bursting with bitter outrage, very high-pitched, strained and cracking voice, sharp and explosive, the swear word stretched out a little for emphasis, then finishing the sentence quickly in one short breath", 1, [
    "Ối giời ơi, mẹ thằng khùng này, tao làm gì mà mày đánh tao!",
    "Đù má, ai để cái ghế ở đây vậy, đau chết bà tao rồi!",
    "Mẹ nó chứ, vừa mới mua xong đã hỏng, đồ ăn cướp!",
    "Thằng ôn con, trả cái điện thoại đây cho tao, đứng lại!",
    "Trời đất ơi, cha mẹ nhà nó, ai ăn mất cái bánh của tao rồi?"])
EMO = {"chui": CHUI, **EMO}
EXTRA_ST = {"chui": 5}  # chửi: nâng thêm 5 nửa cung (tổng +7) cho gắt gỏng (người dùng 30/11)

# câu có NHẤN chữ (*chữ*) — dạy LoRA cách nhấn nhá: cùng cảm xúc nhưng nhấn ở chỗ khác nhau
EMPH = {
    "binh-thuong": ["Mình nói là *ngày mai*, chứ có phải hôm nay đâu mà cậu cuống lên thế.", "Cái áo này *không phải* của tớ, tớ mượn của thằng bạn thôi."],
    "vui": ["Cậu biết gì không, tớ *đỗ rồi*, đỗ thật rồi đấy!", "Hôm nay *cả nhà* cùng đi chơi, lại còn có *kem* nữa chứ!"],
    "het": ["Đừng có *động* vào nó, nó *nổ* bây giờ!", "*Ai* để cái nồi lên bếp mà bỏ đi vậy hả?!"],
    "gian": ["Tôi bảo là *tắt* đèn, không phải là *bật* lên!", "Cậu làm hỏng *chiếc xe* của tôi, mà còn dám bảo *không phải* lỗi của cậu à?"],
    "chan": ["Ừ, *tuyệt vời*, lại thêm một cái báo cáo nữa.", "Cậu *chắc chắn* đây là ý tưởng hay nhất à? Ừ. Thế thì tốt."],
    "buon": ["Cậu hứa là sẽ *quay lại*, mà đã ba năm rồi.", "Ngày xưa nhà mình *vui* lắm, giờ chỉ còn mình tôi."],
    "ngac-nhien": ["Cái gì? Cậu bảo *ai* trúng số cơ?", "Khoan, *ông ấy* mới là người đứng sau chuyện này sao?"],
    "tu-hao": ["Tôi là *người duy nhất* trong xóm làm được món này đấy.", "Đã bảo rồi, *chuyện nhỏ*, đúng không nào?"],
    "dac-y": ["Tớ biết *tỏng* cậu giấu ở đâu rồi nhé.", "Ai bảo cậu *không tin* tớ, giờ thì thấy chưa?"],
    "so": ["Tôi thề là tôi *vừa nghe thấy* tiếng bước chân sau lưng.", "Đừng quay lại, *nó* đang đứng ngay sau cậu đấy."],
    "gat-gong": ["Ồ, *tất nhiên* rồi, cậu luôn luôn đúng mà.", "Chà, *thiên tài* của chúng ta lại có ý tưởng mới này."],
    "quyet-tam": ["Lần này *nhất định* tôi sẽ thắng, không *bao giờ* bỏ cuộc!", "Nếu cậu không đi, thì *tôi* đi một mình."],
}


def norm(s): return re.sub(r"\W+", " ", s.lower()).strip()


def listen_ok(pcm, text):
    f = RAW / "_nghe.wav"; tg.wav_write(f, pcm); got = nl.transcribe(f)
    a, b = norm(text).split(), norm(got).split()
    ok = len(b) <= len(a) * 1.3 + 2 and difflib.SequenceMatcher(None, a, b).ratio() > 0.75
    if not ok: print(f"    ⚠ nghe lại lệch: {got[:80]!r}", flush=True)
    return ok


def lift(pcm, extra=0):  # nâng tông như kênh: ×1.12 và +2 nửa cung (cùng công thức tang-toc.py)
    x = np.frombuffer(pcm, dtype="<i2").astype(np.float64) / 32768
    p = 2 ** ((2 + extra) / 12); n = int(len(x) / p); x = np.interp(np.arange(n) * p, np.arange(len(x)), x)
    return ts.wsola(x, 1.12 / p, tg.SR)


def main():
    argv = sys.argv[1:]; mx = int(argv[argv.index("--toi-da") + 1]) if "--toi-da" in argv else 10**9
    chon = [a for a in argv if a in EMO] or list(EMO)
    meta = OUT / "metadata.csv"; rows = [l.rstrip("\n").split("|", 1) for l in meta.read_text(encoding="utf-8").splitlines() if "|" in l] if meta.exists() else []
    have = {r[0] for r in rows}; seen = {norm(r[1]) for r in rows}; made = 0
    # xen kẽ các cảm xúc (câu 1 của mọi cảm xúc trước, rồi câu 2...) để lượt ít cũng đủ cả bộ
    todo = [(e, i, t) for i in range(5) for e in chon for t in EMO[e][2][i:i + 1]]
    todo += [(e, 5 + i, t) for i in range(2) for e in chon for t in EMPH.get(e, [])[i:i + 1]]  # rồi tới các câu nhấn nhá
    for emo, i, text in todo:
        stressed, text = text, text.replace("*", "")  # prompt giữ *dấu nhấn*; lời lưu/đối chiếu bỏ dấu
        name = f"cx_{emo}_{i + 1:02d}.wav"
        if name in have or norm(text) in seen: continue
        note, loud, _ = EMO[emo]  # khung prompt đầy đủ của tao-giong.py (có luật "đọc đúng MỘT lượt, không đọc chỉ dẫn")
        prompt = tg.gemini_prompt({"style": STYLE + ".", "notes": {"neutral": note}}, [{"expr": None, "loud": loud, "text": stressed, "idx": i}])
        pcm = None
        for att in range(1, 3):  # tối đa 2 lượt đọc mỗi câu (đỡ đốt hạn mức vào câu lỗi)
            try: raw = tg.gemini_synth(prompt, VOICE, MODEL)
            except tg.DailyQuota: print("⛔ hết lượt mọi key gemini-3.8 — dừng, mai chạy tiếp"); return finish(rows, meta, made)
            except Exception as e: print(f"  ⛔ {emo}-{i + 1}: {str(e)[:100]}", flush=True); continue
            raw = tg.squeeze_silence(raw); secs = len(raw) / 2 / tg.SR; expect = len(text) / 12 + 0.6
            if not (expect * 0.4 < secs < expect * 3.0 and 2.2 <= secs <= 14): print(f"    ✗ độ dài {secs:.1f}s (dự kiến {expect:.1f}s) → đọc lại", flush=True); continue
            raw = tg.normalize(raw)
            if listen_ok(raw, text): pcm = raw; break
        if pcm is None: print(f"  ✗ bỏ {emo}-{i + 1}", flush=True); continue
        tg.wav_write(RAW / name, pcm); y = lift(pcm, EXTRA_ST.get(emo, 0))
        if float(np.sqrt((y ** 2).mean())) < 0.02: continue
        sf.write(OUT / "raw_audio" / name, y.astype("float32"), tg.SR, subtype="PCM_16"); rows.append([name, text]); seen.add(norm(text)); made += 1
        print(f"  ✔ {name} {len(y) / tg.SR:.1f}s  {text[:50]}", flush=True)
        if made % 5 == 0: finish(rows, meta, made, quiet=True)
        if made >= mx: break
        time.sleep(1)
    finish(rows, meta, made)


def finish(rows, meta, made, quiet=False):
    meta.write_text("\n".join("|".join(r) for r in rows) + "\n", encoding="utf-8")
    if not quiet:
        tot = sum(sf.info(OUT / "raw_audio" / r[0]).duration for r in rows)
        print(f"thêm {made} clip · tổng {len(rows)} clip · {tot / 60:.1f} phút → {OUT}")


if __name__ == "__main__": main()
