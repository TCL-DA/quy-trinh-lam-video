# -*- coding: utf-8 -*-
"""Cấp quyền YouTube MỘT LẦN — chạy xong là xong, lần sau không phải làm lại.

    python cap_quyen.py

Script sẽ mở trình duyệt cho bạn bấm đồng ý, rồi cất "chìa khoá" (refresh token)
vào file token.json trong thư mục khoá. Từ lúc đó máy tự vào được, không hỏi lại nữa.

CẦN CÓ TRƯỚC: file client_secret.json tải từ Google Cloud Console, đặt vào
thư mục khoá (mặc định ~/.youtube-khoa). Cách lấy: xem README.md cùng thư mục script.

⛔ client_secret.json và token.json là CHÌA KHOÁ VÀO KÊNH của bạn.
   Không đẩy lên GitHub, không gửi cho ai, không để trong thư mục repo.
"""
import json
import os
import sys

HERE = os.environ.get("YT_KHOA_DIR") or os.path.join(os.path.expanduser("~"), ".youtube-khoa")
os.makedirs(HERE, exist_ok=True)
BI_MAT = os.path.join(HERE, "client_secret.json")
TOKEN = os.path.join(HERE, "token.json")

# Thêm quyền thì phải XOÁ token.json rồi chạy lại script này.
#
# "youtube" = sửa được tiêu đề, mô tả, tag, chế độ riêng tư của video ĐÃ CÓ.
#             Google KHÔNG có quyền hẹp kiểu "chỉ sửa mô tả", nên đây đã là mức
#             hẹp nhất dùng được; vẫn hẹp hơn youtube.force-ssl.
# "youtube.upload" = ĐĂNG video mới. Dùng cho công cụ youtube_dang_video. Quyền này CHỈ cho đăng, không
#             cho xoá video. Server vẫn cố ý không có công cụ xoá.
# Muốn TRẢ LỜI bình luận thì thêm:  youtube.force-ssl
QUYEN = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]


def main():
    if not os.path.exists(BI_MAT):
        print("CHUA CO file client_secret.json")
        print()
        print("Cach lay (xem chi tiet trong README.md):")
        print("  1. console.cloud.google.com -> tao project")
        print("  2. bat YouTube Data API v3 + YouTube Analytics API")
        print("  3. Credentials -> Create OAuth client ID -> Desktop app")
        print("  4. tai file JSON ve, doi ten thanh client_secret.json")
        print("  5. dat vao: %s" % HERE)
        sys.exit(1)

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        print("Chua cai thu vien. Chay:")
        print("  pip install google-auth-oauthlib google-api-python-client")
        sys.exit(1)

    print("Dang mo trinh duyet de ban bam dong y...")
    print("(Neu thay canh bao 'Google hasn't verified this app' thi bam")
    print(" Advanced -> Go to <ten app> (unsafe). Do la app CUA BAN, khong sao.)")
    print()

    flow = InstalledAppFlow.from_client_secrets_file(BI_MAT, QUYEN)
    creds = flow.run_local_server(port=0, prompt="consent")

    with open(TOKEN, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    try:
        os.chmod(TOKEN, 0o600)
    except OSError:
        pass

    # Thử gọi API luôn cho chắc là dùng được, không chỉ "lưu token xong"
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    r = yt.channels().list(part="snippet,statistics", mine=True).execute()
    if not r.get("items"):
        print("Cap quyen xong nhung tai khoan nay khong co kenh nao.")
        print("Dang nhap dung tai khoan so huu kenh roi chay lai.")
        sys.exit(1)

    k = r["items"][0]
    tk = k.get("statistics", {})
    print()
    print("XONG. Da noi duoc vao kenh:")
    print("  ten kenh   : %s" % k["snippet"]["title"])
    print("  ma kenh    : %s" % k["id"])
    print("  nguoi dang ky: %s" % tk.get("subscriberCount", "an"))
    print("  so video   : %s" % tk.get("videoCount", "?"))
    print("  luot xem   : %s" % tk.get("viewCount", "?"))
    print()
    print("Chia khoa da cat o: %s" % TOKEN)
    print("DUNG dua file nay cho ai, dung day len GitHub.")


if __name__ == "__main__":
    main()
