"""Chọn đoạn mẫu cho giọng nhái giống nhất từ một bản thu dài.
  chon_mau.py chep <ban_thu> <thu_muc>   -> chép lời từng câu ra cau.json (sửa tay chỗ sai rồi mới chọn)
  chon_mau.py chon <thu_muc>             -> nhái thử từng đoạn, xếp hạng theo giọng thật ở phần còn lại
"""
import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

from do_giong import DoGiong, giong_nhau
from giong_core import MODEL_DIR, chuan_hoa

SR = 24000
DAI_MIN, DAI_MAX = 5.0, 11.0
CUA_SO = 6.0            # giây; cửa sổ lấy vết giọng thật
NGHI_TOI_DA = 1.2       # hai câu cách nhau xa hơn thì không ghép chung một mẫu
CHU_DAT = 0.93          # nhái ra sai chữ nhiều hơn mức này thì loại
CAU_THU = (
    "Chào anh chị, hôm nay em giới thiệu sản phẩm bên em mới làm xong.",
    "Cái này để chiều em kiểm tra lại rồi em báo anh liền nha.",
    "Món này lên màu đều lắm, ăn thử thấy ngọt, hậu vị rõ ràng.",
)


def whisper():
    from faster_whisper import WhisperModel
    return WhisperModel("large-v3", device="cpu", compute_type="int8")


def khop_chu(a: str, b: str) -> float:
    tach = lambda s: re.sub(r"[^\w ]", " ", s.lower().replace("dùm", "giùm")).split()
    return difflib.SequenceMatcher(None, tach(a), tach(b)).ratio()


def chep(ban_thu: str, thu_muc: Path) -> None:
    from faster_whisper.audio import decode_audio
    thu_muc.mkdir(parents=True, exist_ok=True)
    wav = decode_audio(ban_thu, sampling_rate=SR)
    sf.write(thu_muc / "goc.wav", wav, SR)
    doan, _ = whisper().transcribe(ban_thu, language="vi", word_timestamps=True, beam_size=5)
    cau = [{"a": round(d.words[0].start, 2), "b": round(d.words[-1].end, 2), "loi": d.text.strip(),
            "tin": round(min(w.probability for w in d.words), 2)} for d in doan if d.words]
    (thu_muc / "cau.json").write_text(json.dumps(cau, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(wav)/SR:.1f}s dinh {np.abs(wav).max():.2f}")
    for c in cau:
        print(c)


def ghep(cau: list[dict]) -> list[dict]:
    """Mọi chuỗi câu liền nhau dài DAI_MIN..DAI_MAX giây."""
    ra = []
    for i in range(len(cau)):
        for j in range(i, len(cau)):
            if not cau[j]["loi"] or (j > i and cau[j]["a"] - cau[j - 1]["b"] > NGHI_TOI_DA):
                break       # câu bỏ trống lời = nghe không chắc, không cho lọt vào mẫu
            dai = cau[j]["b"] - cau[i]["a"]
            if dai > DAI_MAX:
                break
            if dai >= DAI_MIN:
                ra.append({"a": cau[i]["a"], "b": cau[j]["b"], "loi": " ".join(c["loi"] for c in cau[i:j + 1])})
    return ra


def chon(thu_muc: Path) -> None:
    from omnivoice import OmniVoice
    goc, _ = sf.read(thu_muc / "goc.wav", dtype="float32")
    cau = json.loads((thu_muc / "cau.json").read_text(encoding="utf-8"))
    ung_vien = ghep(cau)
    do = DoGiong()
    cat = lambda a, b: goc[max(0, int((a - 0.08) * SR)): int((b + 0.12) * SR)]
    cua = [{"a": t, "b": t + CUA_SO} for t in np.arange(cau[0]["a"], cau[-1]["b"] - CUA_SO, CUA_SO / 2)]
    vet_cau = [(c, do.vet(cat(c["a"], c["b"]), SR)) for c in cua]
    tran = [giong_nhau(v, np.mean([u for k, u in vet_cau if k["b"] <= c["a"] or k["a"] >= c["b"]], axis=0)) for c, v in vet_cau]
    print(f"{len(ung_vien)} doan ung vien. Giong that tu so voi minh: {np.mean(tran):.3f} (muc tran)")
    model = OmniVoice.from_pretrained(str(MODEL_DIR), device_map="cuda:0", dtype=torch.float16)
    (thu_muc / "thu").mkdir(exist_ok=True)
    for n, u in enumerate(ung_vien):
        w = cat(u["a"], u["b"])
        w = w * (0.9 / np.abs(w).max())
        sf.write(thu_muc / "thu" / f"mau{n:02d}.wav", w, SR)
        p = model.create_voice_clone_prompt(ref_audio=(torch.from_numpy(w), SR), ref_text=chuan_hoa(u["loi"]))
        ngoai = np.mean([v for c, v in vet_cau if c["b"] <= u["a"] or c["a"] >= u["b"]], axis=0)
        diem = []
        for k, t in enumerate(CAU_THU):
            torch.manual_seed(k)
            am = model.generate(text=t, language="vi", voice_clone_prompt=p)[0]
            sf.write(thu_muc / "thu" / f"nhai{n:02d}_{k}.wav", am, model.sampling_rate)
            diem.append(giong_nhau(do.vet(am, model.sampling_rate), ngoai))
        u.update(n=n, giong=float(np.mean(diem)), thap=float(min(diem)))
    del model
    torch.cuda.empty_cache()
    ung_vien.sort(key=lambda u: -u["giong"])
    w = whisper()
    for u in ung_vien[:6]:
        u["chu"] = min(khop_chu(t, " ".join(d.text for d in w.transcribe(
            str(thu_muc / "thu" / f"nhai{u['n']:02d}_{k}.wav"), language="vi")[0])) for k, t in enumerate(CAU_THU))
    for u in ung_vien:
        print(f"mau{u['n']:02d} {u['a']:.1f}-{u['b']:.1f}s giong {u['giong']:.3f} thap {u['thap']:.3f} "
              f"chu {u.get('chu', float('nan')):.2f} | {u['loi'][:70]}")
    dat = [u for u in ung_vien[:6] if u["chu"] >= CHU_DAT]
    (thu_muc / "xep-hang.json").write_text(json.dumps(ung_vien, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CHON", dat[0] if dat else "khong doan nao dat")


if __name__ == "__main__":
    chep(sys.argv[2], Path(sys.argv[3])) if sys.argv[1] == "chep" else chon(Path(sys.argv[2]))
