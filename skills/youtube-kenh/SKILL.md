---
name: youtube-kenh
description: Đăng và quản lý video trên kênh YouTube của người dùng qua MCP youtube-kenh, gồm đăng video, sửa tiêu đề, mô tả, ảnh bìa, phụ đề, xem số liệu, bình luận, lấy lời thoại. Có script cắt khung hình để AI xem một file video. Dùng khi người dùng nói "đăng YouTube", "kênh YouTube", "đổi tiêu đề video", "viết mô tả video", "mốc chương", "số liệu kênh", "xem giùm video này".
---

# Kênh YouTube

Cần nối MCP trước, theo `$env:VIDEO_BO_CONG_CU\mcp_youtube\README.md`. Luôn gọi `youtube_kiem_tra` trước khi kết luận về kết nối.

## Luật an toàn

- Đăng video mới luôn để `private`. Người dùng duyệt tiêu đề, mô tả rồi mới chuyển `public`.
- `youtube_sua_video` có hiệu lực ngay với người xem. Đưa nội dung mới cho người dùng duyệt trước.
- `youtube_thay_hang_loat` gọi lần đầu chỉ xem trước. Người dùng duyệt danh sách rồi mới gọi lại với `thuc_thi=true`.
- Không có công cụ xóa video. Muốn xóa thì người dùng tự làm trong YouTube Studio.
- Không in, không gửi nội dung `client_secret.json` và `token.json`.

## Tiêu đề, mô tả, mốc chương

- Tiêu đề tối đa 100 ký tự, mô tả 5000, tổng tag 500. YouTube không nhận dấu `<` và `>`.
- Mốc chương: mốc đầu đúng `00:00`, ít nhất 3 mốc, mỗi đoạn từ 10 giây. Ghép thêm intro thì phải cộng bù mọi mốc sau.
- Video không có tiếng thì ghi rõ ở đầu mô tả. Chi tiết nào không thấy trong hình thì hỏi, không tự bịa.
- Ảnh bìa 1280×720, tối đa 2 MB. Chữ phải đọc được ở cỡ nhỏ 320×180.

## Xem nội dung một video

1. Thử `youtube_loi_thoai` trước: có lời thoại kèm mốc giờ, không cần file, không cần cấp quyền.
2. Cần nhìn hình thì cắt khung từ file trên máy rồi đọc từng tấm ghép:

```powershell
python "$env:VIDEO_BO_CONG_CU\skills\youtube-kenh\scripts\xem_video.py" "video.mp4" --giay 10
```

## Bẫy hay gặp

- `youtube_video` trả video mới nhất trước.
- Đọc lại ngay sau khi sửa có thể thấy bản cũ. Tin trường `sau` trong kết quả của lệnh sửa.
- Số video của kênh chỉ đếm video công khai.
- Quyền hết hạn sau 7 ngày nếu app Google còn ở chế độ Testing.
