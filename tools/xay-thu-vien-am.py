"""Dựng thư viện âm thanh thật cho kênh: assets/sfx/<tên>_<n>.ogg (nhiều biến thể, engine tự chọn để không lặp đều đều).
Nguồn: chỉ giấy phép an toàn thương mại (CC0 / public domain). Gói gốc tải về để ở sfx-nguon/ (không chỉnh sửa).
Chạy lại an toàn: xoá các file do script tạo rồi chép lại. Ghi nguồn vào assets/sfx/NGUON.md.

Dùng trong kịch bản:  > sfx cua_mo 0.8     (tên không có đuôi file; âm tổng hợp cũ như step/creak/thud cũng tự đổi sang file thật nếu có)
"""
import glob, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
K = ROOT / "sfx-nguon" / "kenney"
OUT = ROOT / "assets" / "sfx"

# tên trong kịch bản → mẫu file nguồn (Kenney, CC0)
MAP = {
    # cửa, đồ gỗ
    "cua_mo": "rpg-audio/**/doorOpen_*.ogg", "cua_dong": "rpg-audio/**/doorClose_*.ogg", "creak": "rpg-audio/**/creak*.ogg",
    "go_ban": "impact-sounds/**/impactWood_medium_*.ogg", "dap_go": "impactWood_heavy", "go_nhe": "impactWood_light",
    # bước chân (step = âm tổng hợp cũ → thay bằng tiếng thật)
    "step": "impact-sounds/**/footstep_concrete_*.ogg", "buoc_go": "footstep_wood", "buoc_tham": "footstep_carpet", "buoc_co": "footstep_grass",
    "buoc_chan": "rpg-audio/**/footstep0*.ogg",
    # sách vở, vải
    "lat_sach": "rpg-audio/**/bookFlip*.ogg", "mo_sach": "rpg-audio/**/bookOpen*.ogg", "gap_sach": "rpg-audio/**/bookClose*.ogg",
    "dat_sach": "rpg-audio/**/bookPlace*.ogg", "vai": "rpg-audio/**/cloth[0-9]*.ogg", "that_lung": "rpg-audio/**/clothBelt*.ogg",
    # bếp, bát đĩa, cốc
    "noi": "rpg-audio/**/metalPot*.ogg", "bat_dia": "impactPlate_light", "dia_vo": "impactPlate_heavy", "clink": "impactGlass_light",
    "coc_vo": "impactGlass_heavy", "coc_cham": "impactGlass_medium", "dao_thot": "rpg-audio/**/chop*.ogg", "dong_xu": "rpg-audio/**/handleCoins*.ogg",
    # va đập, đấm, ngã
    "dam": "impactPunch_heavy", "dam_nhe": "impactPunch_medium", "thud": "impactSoft_heavy", "nga_nhe": "impactSoft_medium",
    "kim_loai": "impactMetal_heavy", "kim_loai_nhe": "impactMetal_light", "lon_thiec": "impactTin_medium", "chuong_lon": "impactBell_heavy",
    # giao diện, game
    "click": "interface-sounds/**/click_*.ogg", "bop": "interface-sounds/**/drop_*.ogg", "sai": "interface-sounds/**/error_*.ogg",
    "dung": "interface-sounds/**/confirmation_*.ogg", "hoi": "interface-sounds/**/question_*.ogg", "cuon_giay": "interface-sounds/**/scroll_*.ogg",
    "len_cap": "digital-audio/**/powerUp*.ogg", "laser": "digital-audio/**/laser*.ogg", "zap": "digital-audio/**/zap*.ogg",
    "xao_bai": "casino-audio/**/card-shuffle*.ogg", "chia_bai": "casino-audio/**/card-place-*.ogg", "xuc_xac": "casino-audio/**/dice-throw-*.ogg",
    # nhạc ngắn (stinger): sax = buồn/thảm, pizzi = rón rén/láu cá, steel = vui tươi, 8bit = thuật ngữ game, hit = kịch tính
    "nhac_sax": "music-jingles/**/jingles_SAX*.ogg", "nhac_pizzi": "music-jingles/**/jingles_PIZZI*.ogg", "nhac_vui": "music-jingles/**/jingles_STEEL*.ogg",
    "nhac_8bit": "music-jingles/**/jingles_NES*.ogg", "nhac_hit": "music-jingles/**/jingles_HIT*.ogg",
}


def files(pat):
    if "/" not in pat: pat = f"impact-sounds/**/{pat}_*.ogg"
    return sorted(glob.glob(str(K / pat), recursive=True))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*_[0-9]*.ogg"): f.unlink()
    rows = []
    for name, pat in MAP.items():
        fs = [f for f in files(pat) if "Preview" not in f]
        if not fs: print("⚠ không thấy:", name, pat); continue
        for i, f in enumerate(fs, 1): shutil.copy2(f, OUT / f"{name}_{i}.ogg")
        rows.append(f"| `{name}` | {len(fs)} | Kenney ({Path(fs[0]).relative_to(K).parts[0]}) | CC0 |")
        print(f"{name:14s} {len(fs)}")
    (OUT / "NGUON.md").write_text("# Nguồn âm thanh (chỉ CC0 / public domain, dùng thương mại được, không cần ghi nguồn)\n\n"
                                  "| Tên | Số biến thể | Nguồn | Giấy phép |\n|---|---|---|---|\n" + "\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys; sys.stdout.reconfigure(encoding="utf-8", errors="replace"); main()
