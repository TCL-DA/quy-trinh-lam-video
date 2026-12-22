"""Trang nhái giọng (chỉ mở trên máy này, 127.0.0.1). Chạy qua mo-giong.ps1."""
from __future__ import annotations

import os
import threading
import time

import gradio as gr

from giong_core import KHO, GiongNoi

CONG = 8093
NGHI_TOI_DA = 45 * 60   # giây không dùng thì tự tắt để trả GPU
CAU_MAU = (
    "Chào anh chị, hôm nay trời đẹp, tôi sẽ kể cho anh chị nghe một câu chuyện nhỏ, "
    "từ lúc bắt đầu cho tới khi mọi việc hoàn thành."
)
NGON_NGU = {"Tiếng Việt": "vi", "Tiếng Anh": "en"}

giong = GiongNoi()
khoa = threading.Lock()
lan_cuoi = [time.monotonic()]


def trang_thai() -> str:
    mau = giong.mau_dang_dung()
    return f"Đang dùng mẫu giọng: **{mau.name}**" if mau else "Chưa có mẫu giọng. Hãy thu ở bước 1."


def luu(am_thanh: str | None, loi: str) -> str:
    lan_cuoi[0] = time.monotonic()
    if not am_thanh:
        raise gr.Error("Chưa có bản thu. Bấm nút thu, đọc câu mẫu rồi bấm dừng.")
    try:
        with khoa:
            giong.luu_mau(am_thanh, loi)
    except ValueError as e:
        raise gr.Error(str(e)) from e
    return trang_thai()


def doc(text: str, ngon_ngu: str, toc_do: float) -> str:
    lan_cuoi[0] = time.monotonic()
    try:
        with khoa:
            return str(giong.doc(text, toc_do, NGON_NGU[ngon_ngu]))
    except ValueError as e:
        raise gr.Error(str(e)) from e


def tat() -> None:
    threading.Timer(1.0, lambda: os._exit(0)).start()
    gr.Info("Đã tắt. Có thể đóng trang này.")


def canh_nghi() -> None:
    while time.monotonic() - lan_cuoi[0] < NGHI_TOI_DA:
        time.sleep(30)
    os._exit(0)


with gr.Blocks(title="Giọng của tôi") as trang:
    gr.Markdown("# Giọng của tôi\nChạy hoàn toàn trên máy này, bản thu không gửi đi đâu.")
    tt = gr.Markdown(trang_thai())
    with gr.Row():
        with gr.Column():
            gr.Markdown("## Bước 1: Thu giọng mẫu\nChỗ yên tĩnh, cách micro một gang tay, đọc tự nhiên câu dưới đây.")
            loi_mau = gr.Textbox(CAU_MAU, label="Câu cần đọc (đọc khác thì sửa chữ cho khớp)", lines=4)
            thu = gr.Audio(sources=["microphone", "upload"], type="filepath", format="wav", label="Bản thu")
            nut_luu = gr.Button("Lưu làm mẫu giọng", variant="primary")
        with gr.Column():
            gr.Markdown("## Bước 2: Gõ chữ, máy đọc bằng giọng đó")
            chu = gr.Textbox("Cảm ơn anh chị đã xem. Hẹn gặp lại ở video tiếp theo.", label="Nội dung cần đọc", lines=4)
            with gr.Row():
                nn = gr.Radio(list(NGON_NGU), value="Tiếng Việt", label="Ngôn ngữ")
                td = gr.Slider(0.7, 1.3, value=1.0, step=0.05, label="Tốc độ đọc")
            nut_doc = gr.Button("Tạo giọng đọc", variant="primary")
            ra = gr.Audio(label="Kết quả", type="filepath", interactive=False, autoplay=False)
            gr.Markdown(f"File lưu tại `{giong.kho_ra}`")
    nut_tat = gr.Button("Xong, tắt chương trình")
    nut_luu.click(luu, [thu, loi_mau], tt)
    nut_doc.click(doc, [chu, nn, td], ra)
    nut_tat.click(tat)

if __name__ == "__main__":
    threading.Thread(target=canh_nghi, daemon=True).start()
    trang.launch(server_name="127.0.0.1", server_port=CONG, share=False, allowed_paths=[str(KHO)])
