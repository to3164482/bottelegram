# bottelegram
# Bot Telegram minh họa

Workflow **Chạy thử bot Telegram** tự kiểm tra hai mẫu PNG khi có push.
Để nhận lệnh từ Telegram, thêm Actions secret `TELEGRAM_BOT_TOKEN`
trong Settings → Secrets and variables → Actions. Sau đó chạy workflow
thủ công với tùy chọn thử với Telegram. Bot nhận lệnh tối đa 10 phút.

Trong chat với bot, gửi `/start`, `/mau`, `/ck 10.000.000` hoặc `/sodu 10.000.000`.
Bạn có thể nhập số tiền liền chữ số hoặc dùng dấu chấm phân cách hàng nghìn.
Ảnh gửi trong chat được đánh dấu MINH HOA và dùng dữ liệu giả lập.

## Xem trước qua App1

Lưu `APP1_API_KEY` trong GitHub Actions Secrets. Sau đó chạy workflow
với `telegram_live` và gửi các lệnh dưới đây trong Telegram:

1. `/app1mau transfer` liệt kê slug của mẫu.
2. `/app1schema transfer SLUG` liệt kê trường của mẫu đã chọn.
3. `/app1preview transfer SLUG money=10.000.000` tạo ảnh xem trước.
   Bổ sung các trường bắt buộc trong schema theo cú pháp `ten=value`.
   Khi giá trị có khoảng trắng, dùng `"content=Du lieu minh hoa"`.

Lệnh App1 luôn yêu cầu ảnh xem trước. Các lệnh `/ck` và `/sodu` vẫn
tạo ảnh minh họa cục bộ.
