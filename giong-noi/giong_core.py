"""Lõi nhái giọng: đọc số tiếng Việt, giữ mẫu giọng, sinh tiếng. Không dính giao diện."""
from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from num2words import num2words

MODEL_DIR = Path(__file__).parent / "model"
KHO = Path(os.environ.get("GIONG_KHO") or Path.home() / "Videos" / "lam-video" / "giong")
MIN_GIAY, MAX_GIAY = 3.0, 20.0
DINH_VO = 0.99          # biên độ coi là vỡ tiếng
RMS_NHO = 0.01          # dưới mức này là thu quá nhỏ
SO_BUOC = 32
SO_BAN = 4              # tạo mấy bản rồi lấy bản giống giọng thật nhất
CHU_DAI = 500           # văn bản dài hơn thì chỉ tạo 1 bản cho nhanh
CUNG_NGUOI = 0.45       # mẫu khác vết giọng chuẩn hơn mức này thì coi là người khác

DON_VI = (
    (r"°\s*C\b", " độ C"),
    (r"%", " phần trăm"),
    (r"(?<=\d)\s*kg\b", " ký"),
    (r"(?<=\d)\s*(?:đ|vnđ|VNĐ|VND)(?!\w)", " đồng"),
)


def _doc_so(m: re.Match) -> str:
    nguyen, le = m.group(1).replace(".", ""), m.group(2)
    chu = num2words(int(nguyen), lang="vi")
    if le:
        chu += " phẩy " + " ".join(num2words(int(c), lang="vi") for c in le)
    return chu


def chuan_hoa(text: str) -> str:
    """'1.850.000đ' / '18,5 %' -> chữ đọc được theo cách viết số của Việt Nam."""
    for mau, thay in DON_VI:
        text = re.sub(mau, thay, text)
    text = re.sub(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?!\w)", _doc_so, text)
    return re.sub(r"[ \t]+", " ", text).strip()


def kiem_mau(wav: np.ndarray, sr: int) -> str | None:
    """Trả về lời báo lỗi nếu bản thu không dùng được, None nếu ổn."""
    giay = len(wav) / sr
    if giay < MIN_GIAY:
        return f"Bản thu chỉ dài {giay:.1f} giây, cần ít nhất {MIN_GIAY:.0f} giây."
    if giay > MAX_GIAY:
        return f"Bản thu dài {giay:.1f} giây, tối đa {MAX_GIAY:.0f} giây. Hãy thu ngắn lại."
    if float(np.sqrt(np.mean(wav**2))) < RMS_NHO:
        return "Tiếng thu quá nhỏ hoặc micro chưa bật. Nói gần micro hơn rồi thu lại."
    if float(np.mean(np.abs(wav) >= DINH_VO)) > 0.001:
        return "Tiếng bị vỡ do nói quá sát micro. Lùi ra khoảng một gang tay rồi thu lại."
    return None


def doc_wav(duong_dan: str) -> tuple[np.ndarray, int]:
    wav, sr = sf.read(duong_dan, dtype="float32", always_2d=True)
    return wav.mean(axis=1), sr


class GiongNoi:
    def __init__(self, kho: Path = KHO) -> None:
        from do_giong import DoGiong
        from omnivoice import OmniVoice

        self.do = DoGiong()
        self.vet = None
        self.kho_mau, self.kho_ra = kho / "mau", kho / "ra"
        self.kho_mau.mkdir(parents=True, exist_ok=True)
        self.kho_ra.mkdir(parents=True, exist_ok=True)
        self.model = OmniVoice.from_pretrained(
            str(MODEL_DIR), device_map="cuda:0", dtype=torch.float16
        )
        self.prompt = None
        moi_nhat = self.mau_dang_dung()
        if moi_nhat:
            self._nap(moi_nhat)

    def mau_dang_dung(self) -> Path | None:
        """Bản thu mới nhất có đủ file lời đi kèm."""
        cac_mau = sorted(p for p in self.kho_mau.glob("mau_*.wav") if p.with_suffix(".txt").exists())
        return cac_mau[-1] if cac_mau else None

    def _nap(self, wav_path: Path) -> None:
        wav, sr = doc_wav(str(wav_path))
        loi = wav_path.with_suffix(".txt").read_text(encoding="utf-8")
        self.prompt = self.model.create_voice_clone_prompt(
            ref_audio=(torch.from_numpy(wav), sr), ref_text=loi
        )
        self.vet = self.do.vet(wav, sr)
        chuan = self.kho_mau / "vet-giong.npy"     # vết giọng lấy từ bản thu dài, tin cậy hơn một mẫu ngắn
        if chuan.exists():
            v = np.load(chuan, allow_pickle=False)
            if float(np.dot(v, self.vet)) >= CUNG_NGUOI:
                self.vet = v

    def luu_mau(self, duong_dan: str, loi: str) -> Path:
        if not loi.strip():
            raise ValueError("Thiếu lời của đoạn thu: gõ đúng câu đã đọc.")
        wav, sr = doc_wav(duong_dan)
        if loi_thu := kiem_mau(wav, sr):
            raise ValueError(loi_thu)
        dich = self.kho_mau / f"mau_{datetime.now():%y%m%d_%H%M%S}.wav"
        sf.write(dich, wav, sr)
        dich.with_suffix(".txt").write_text(chuan_hoa(loi), encoding="utf-8")
        self._nap(dich)
        return dich

    def doc(self, text: str, toc_do: float = 1.0, ngon_ngu: str = "vi") -> Path:
        if self.prompt is None:
            raise ValueError("Chưa có mẫu giọng. Làm bước 1 trước.")
        if not text.strip():
            raise ValueError("Chưa có chữ để đọc.")
        noi_dung = chuan_hoa(text) if ngon_ngu == "vi" else text.strip()
        n = SO_BAN if len(noi_dung) <= CHU_DAI else 1
        cac_ban = self.model.generate(
            text=[noi_dung] * n, language=[ngon_ngu] * n, voice_clone_prompt=[self.prompt] * n,
            speed=[toc_do] * n, num_step=SO_BUOC,
        )
        sr = self.model.sampling_rate
        am = max(cac_ban, key=lambda b: float(np.dot(self.do.vet(b, sr), self.vet)))
        dich = self.kho_ra / f"giong_{datetime.now():%y%m%d_%H%M%S}.wav"
        sf.write(dich, am, sr)
        return dich
