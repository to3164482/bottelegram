import os
import sys
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont
from telegram.ext import Application, CommandHandler

TEMPLATES = {
    "transfer": ("CHUYEN KHOAN GIA LAP", 1),
    "balance": ("SO DU GIA LAP", 0),
}


def make_preview(kind, amount):
    image = Image.new("RGB", (800, 360), "#f3f5ef")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 800, 90), fill="#224c36")
    draw.text((32, 25), TEMPLATES[kind][0], fill="white", font=ImageFont.load_default(size=32))
    formatted = f"{amount:,}".replace(",", ".")
    draw.text((32, 110), f"{formatted} VND", fill="#222923", font=ImageFont.load_default(size=50))
    draw.text((32, 190), "MINH HOA", fill="#556b5a", font=ImageFont.load_default(size=64))
    draw.text((32, 310), "DU LIEU GIA LAP - KHONG XAC NHAN THANH TOAN",
              fill="#222923", font=ImageFont.load_default(size=20))
    photo = BytesIO()
    image.save(photo, format="PNG")
    photo.seek(0)
    return photo


async def help_message(update, context):
    await update.effective_message.reply_text(
        "/demo transfer 500000 — Chuyển khoản giả lập\n"
        "/demo balance 1250000 — Số dư giả lập"
    )


async def demo(update, context):
    args = context.args
    if len(args) != 2 or args[0] not in TEMPLATES:
        await help_message(update, context)
        return
    kind, raw_amount = args
    if not (raw_amount.isascii() and raw_amount.isdigit() and len(raw_amount) <= 13):
        await update.effective_message.reply_text("Nhập số nguyên, ví dụ 500000.")
        return
    amount = int(raw_amount)
    if not TEMPLATES[kind][1] <= amount <= 10**12:
        await update.effective_message.reply_text("Số tiền ngoài phạm vi của mẫu.")
        return
    with make_preview(kind, amount) as photo:
        await update.effective_message.reply_photo(photo, caption="MINH HỌA · Dữ liệu giả lập")


def main():
    if sys.argv[1:] == ["--check"]:
        for kind, (_, minimum) in TEMPLATES.items():
            with make_preview(kind, minimum) as photo, Image.open(photo) as image:
                image.load()
                if image.format != "PNG" or image.size != (800, 360):
                    raise RuntimeError(f"Ảnh mẫu không hợp lệ: {kind}")
        print("Đã kiểm tra hai mẫu PNG.")
        return
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Thiếu biến môi trường TELEGRAM_BOT_TOKEN")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler(["start", "mau"], help_message))
    app.add_handler(CommandHandler("demo", demo))
    app.run_polling()


if __name__ == "__main__":
    main()
