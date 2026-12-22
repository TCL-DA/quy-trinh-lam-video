"""Đọc một đoạn chữ bằng mẫu giọng đang dùng, ghi ra MP3.  doc_chu.py <chữ> <file.mp3> <vi|en> <tốc độ>"""
import sys

import soundfile as sf

from giong_core import GiongNoi


def main() -> None:
    chu, ra, ngon_ngu, toc_do = sys.argv[1:]
    try:
        wav = GiongNoi().doc(chu, float(toc_do), ngon_ngu)
    except ValueError as e:
        sys.exit(str(e))
    am, sr = sf.read(wav)
    sf.write(ra, am, sr, format="MP3")
    wav.unlink()
    print(f"XONG {len(am) / sr:.1f} giây: {ra}")


if __name__ == "__main__":
    main()
