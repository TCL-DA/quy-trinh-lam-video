---
name: lam-video
description: Làm trọn một video TikTok, Reels, Shorts hoặc YouTube theo quy trình 6 bước (prompt, style, 3D, motion, cut, post), tự chọn công cụ phù hợp trong bộ. Dùng khi người dùng nói "làm video", "làm phim", "video TikTok", "video YouTube", "làm Shorts", "làm Reels", "video giới thiệu", "video giải thích", "làm theo quy trình video".
---

# Làm video theo 6 bước

Kho video là `$env:VIDEO_KHO`, mặc định `~\Videos\lam-video`. Công cụ nằm trong `<kho>\_cong-cu`.
Thư mục repo của bộ này là `$env:VIDEO_BO_CONG_CU`. Mỗi video để một thư mục `<kho>\<YYMMDD>_<ten-video>`.

## 1. Prompt

Cần biết: mục đích, người xem, nơi đăng, độ dài, việc cá nhân hay kinh doanh. Thiếu thì hỏi gộp một lần.
Dọc 1080×1920 cho TikTok, Reels, Shorts; ngang 1920×1080 cho YouTube.
Viết kịch bản từng cảnh: lời thoại, hình, số giây. 3 giây đầu phải giữ được người xem.

## 2. Style

Dựng một khung tĩnh, đưa người dùng duyệt, rồi mới làm chuyển động.

## 3. 3D và hình ảnh

Hỏi người dùng có ảnh, logo thật không và ưu tiên dùng. Vật thể 3D dựng bằng Three.js.

## 4. Motion

| Việc | Cách làm |
|---|---|
| Video giải thích, giới thiệu, đồ họa | Đọc `<kho>\_cong-cu\explainer-video\skills\explainer-video\SKILL.md` |
| Người que, bảng trắng | Đọc `<kho>\_cong-cu\stickman-video-director\skills\directing-stickman-videos\SKILL.md` |
| Trang HTML động tự viết | `node <kho>\_cong-cu\seek2mp4\dist\cli.js render trang.html -o ra.mp4 --width 1080 --height 1920 --fps 60 --duration 10` |

Lưu ý khi dùng `explainer-video`:

- `EXPLAINER_ROOT` là `<kho>\_cong-cu\explainer-video`, đã cài sẵn, không tải lại.
- Giọng Việt: `--lang vi` (nam) hoặc `--lang vi-female` (nữ). Giọng này gửi lời thoại lên máy chủ Microsoft nên cần mạng.
- Kết quả ghi `engine: offline-fallback` nghĩa là file tiếng **câm**, phải tạo lại.
- Phụ đề tự chia hay mất dấu câu và ngắt giữa câu. Viết lại theo câu, chỉ lấy mốc giờ từ `words`.

Lưu ý khi dùng `directing-stickman-videos`:

- Kiểu B3, B7, B9, B10 không cần API tạo ảnh. Các kiểu B khác có thể tốn phí, hỏi trước khi dùng.
- Giọng đọc dùng `scripts/edge-tts-narrate.mjs`, có tiếng Việt và miễn phí.
- Kiểm font bằng `b-caption-font.mjs` để chắc dấu tiếng Việt hiện đủ.

Hai bộ trên có đoạn giới thiệu dịch vụ trả phí của bên thứ ba. Không tự dùng, không gợi ý người dùng mua.
`seek2mp4` chạy trang không có lớp cách ly, nên chỉ xuất trang tự viết hoặc trang người dùng đưa.

## 5. Cut

- Nhiều ảnh, clip theo nhạc: skill `autocut-video`.
- Một video quay sẵn, cắt im lặng, phụ đề: skill `video-editing-skill`.
- Giọng của chính người dùng: skill `giong-noi`. Mô hình cấm dùng thương mại, nên video kinh doanh thì dùng Edge TTS.
- Nhạc: skill `lam-nhac`, hoặc `nhac_nen.py` của `autocut-video`.

Trước khi giao, tách vài khung bằng ffmpeg và **xem bằng mắt**: chữ không bị cắt, dấu tiếng Việt đúng,
phụ đề khớp lời. Kiểm có luồng tiếng bằng `ffprobe -select_streams a`.

## 6. Post

- YouTube: skill `youtube-kenh`, luôn đăng `private`. Người dùng duyệt tiêu đề và mô tả rồi mới công khai.
- TikTok: chưa có công cụ đăng. Giao file MP4 kèm lời đăng.
