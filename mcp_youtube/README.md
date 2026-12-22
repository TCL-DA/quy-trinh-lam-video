# Nối kênh YouTube vào Claude Code

Làm một lần, khoảng 10 phút. Bạn tự tạo khóa trên tài khoản Google của mình, không dùng chung khóa với ai.

> `client_secret.json` và `token.json` là chìa khóa vào kênh. Không gửi cho ai, không đưa lên GitHub.

## 1. Tạo project trên Google Cloud

1. Mở https://console.cloud.google.com bằng **đúng tài khoản sở hữu kênh**.
2. Bấm ô chọn project ở góc trên bên trái, chọn **New Project**, đặt tên rồi bấm **Create**.
3. Kiểm lại ô chọn project đang hiện đúng tên vừa tạo.

## 2. Bật API

Vào **APIs & Services → Library**, tìm và bấm **Enable** cho `YouTube Data API v3` và `YouTube Analytics API`.

## 3. Khai báo ứng dụng

Vào **OAuth consent screen** (giao diện mới tên là **Google Auth Platform**):

- Loại người dùng: **External**.
- Điền tên ứng dụng và email của bạn.
- Mục **Test users**: thêm chính email của bạn. Thiếu bước này Google sẽ chặn với lỗi 403.

## 4. Tạo khóa

Vào **Credentials → Create Credentials → OAuth client ID**, chọn **Desktop app**, bấm **Create** rồi **Download JSON**.

Đổi tên file thành `client_secret.json` và đặt vào thư mục `.youtube-khoa` trong thư mục người dùng:

```powershell
New-Item -ItemType Directory -Force "$HOME\.youtube-khoa"
Move-Item "$HOME\Downloads\client_secret*.json" "$HOME\.youtube-khoa\client_secret.json"
```

Muốn để chỗ khác thì đặt biến môi trường `YT_KHOA_DIR`.

## 5. Cấp quyền và nối vào Claude Code

Chạy trong thư mục repo:

```powershell
python -m pip install -r mcp_youtube\requirements.txt
python mcp_youtube\cap_quyen.py
claude mcp add youtube-kenh -s user -- python "$PWD\mcp_youtube\server.py"
```

Trình duyệt sẽ mở để bạn đồng ý. Gặp màn hình *"Google hasn't verified this app"* thì bấm **Advanced → Go to…**,
vì đây là ứng dụng do chính bạn vừa tạo. Thấy in ra tên kênh là xong. Mở lại Claude Code để dùng.

Quyền xin gồm đọc kênh, đọc số liệu, sửa video, đăng video, quản lý phụ đề và bình luận.
Quyền cuối cùng của Google cho phép cả xóa video, nhưng bộ này không có công cụ xóa.

## Lưu ý

- Ứng dụng ở chế độ **Testing** thì cứ 7 ngày phải chạy lại `cap_quyen.py`. Vào **Audience → Publish app** để khỏi lặp lại.
- Ứng dụng chưa được Google kiểm duyệt thì video đăng qua API có thể bị khóa ở chế độ riêng tư. Khi đó chuyển công khai trong YouTube Studio, hoặc tải lên bằng tay.
- Kênh chưa xác minh chỉ đăng được video tối đa 15 phút.
- Muốn tìm video công khai của người khác thì tạo thêm **API key**, lưu vào `api_key.txt` trong cùng thư mục khóa.

Các dự án được dùng lại: [NGUON.md](NGUON.md).
