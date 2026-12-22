# Quy trình 6 bước

## 1. Prompt: chốt nội dung

Trả lời đủ các câu này rồi mới dựng hình:

- Video để làm gì, cho ai xem?
- Đăng ở đâu? TikTok, Reels, Shorts: dọc 1080×1920. YouTube: ngang 1920×1080.
- Dài bao nhiêu giây?
- Từng cảnh nói gì, hiện gì? 3 giây đầu phải có thứ giữ người xem lại.

Có video mẫu thì xem kỹ nhịp cảnh, cỡ chữ và cách chuyển cảnh của mẫu trước.

## 2. Style: chốt phong cách

Dựng **một khung hình tĩnh** và duyệt trước khi làm chuyển động. Sửa một khung nhanh hơn nhiều so với sửa cả phim.

Phong cách gợi ý cho video ngắn: mỗi cảnh một nền màu rực gần như trơn, một vật thể 3D bóng ở giữa,
góc dưới trái là tên rất to và đậm kèm một dòng mô tả ngắn.

## 3. 3D và hình ảnh

- Ưu tiên ảnh thật, logo thật của mình.
- Vật thể 3D: dựng bằng Three.js trong `explainer-video`.
- Ảnh do AI tạo: dùng công cụ bạn có, ví dụ ComfyUI.

## 4. Motion: làm chuyển động

| Muốn làm | Dùng |
|---|---|
| Video giải thích, giới thiệu sản phẩm, đồ họa | `explainer-video` |
| Người que, bảng trắng, kể chuyện | `directing-stickman-videos` |
| Trang HTML tự viết (CSS, GSAP, Three.js, Lottie) | `seek2mp4`, xem mẫu [vi-du/trang-dong.html](vi-du/trang-dong.html) |

## 5. Cut: cắt ghép, tiếng, phụ đề

| Muốn làm | Dùng |
|---|---|
| Nhiều ảnh và clip cắt theo nhịp nhạc | `autocut-video` |
| Một video quay sẵn: cắt im lặng, thêm phụ đề | `video-editing-skill` |
| Giọng đọc tiếng Việt | Edge TTS trong `explainer-video`, hoặc `giong-noi` |
| Nhạc nền | `lam-nhac`, hoặc `nhac_nen.py` trong `autocut-video` |

Kiểm trước khi giao:

- Xem lại vài khung ở đầu, giữa, cuối phim.
- Chữ không bị cắt mép, dấu tiếng Việt đúng.
- Phụ đề khớp lời, không ngắt giữa câu.
- Có tiếng, và nhạc không lấn giọng đọc.

## 6. Post: đăng bài

- **YouTube:** `youtube-kenh` đăng ở chế độ riêng tư. Bạn xem lại tiêu đề, mô tả rồi mới chuyển sang công khai.
- **TikTok:** bộ này chưa có công cụ đăng. Tự tải file MP4 lên; lời đăng thì nhờ Claude viết sẵn.

## Nơi để file

Mỗi video một thư mục riêng: `Videos\lam-video\<YYMMDD>_<ten-video>`.
