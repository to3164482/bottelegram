# bottelegram
# Bot Telegram minh họa

Workflow **Chạy thử bot Telegram** tự kiểm tra hai mẫu PNG khi có push.
Để nhận lệnh từ Telegram, thêm Actions secret `TELEGRAM_BOT_TOKEN`
trong Settings → Secrets and variables → Actions. Sau đó chạy workflow
thủ công với tùy chọn thử với Telegram. Bot nhận lệnh tối đa 10 phút.

Trong chat với bot, gửi `/start`, `/mau`, `/ck 10.000.000` hoặc `/sodu 10.000.000`.
Bạn có thể nhập số tiền liền chữ số hoặc dùng dấu chấm phân cách hàng nghìn.
Ảnh gửi trong chat được đánh dấu MINH HOA và dùng dữ liệu giả lập.
