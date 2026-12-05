import os
import re
import shlex
from urllib.parse import quote, urlsplit

import httpx
from telegram.ext import CommandHandler

BASE_URL = "https://app1.taobillck.org/api/public/v1"
TYPES = {"transfer", "balance", "transaction", "lock", "kyc", "ticket"}
FLAGS = {"is_preview", "return_base64"}


class App1Error(Exception):
    pass


async def request(client, path, body=None):
    if body is None:
        response = await client.get(path)
    else:
        response = await client.post(path, json=body)
    if response.status_code in (401, 403):
        raise App1Error("App1 từ chối truy cập. Kiểm tra quyền của APP1_API_KEY.")
    if response.status_code == 429:
        raise App1Error("App1 đang giới hạn tần suất. Hãy thử lại sau.")
    if response.is_error:
        raise App1Error(f"App1 trả lỗi HTTP {response.status_code}. Kiểm tra mẫu và dữ liệu.")
    result = response.json()
    if not isinstance(result, dict) or result.get("ok") is not True or "data" not in result:
        raise App1Error("App1 không trả dữ liệu hợp lệ.")
    return result["data"]


def preview_body(fields, assignments):
    allowed = {field["name"]: field for field in fields if field["name"] not in FLAGS}
    body = {}
    for item in assignments:
        key, separator, value = item.partition("=")
        if not separator or key not in allowed or key in body or not value.strip():
            raise App1Error("Trường sai hoặc bị lặp. Dùng tên trường từ /app1schema.")
        if key == "money":
            if not re.fullmatch(r"(?:[0-9]{1,13}|[0-9]{1,3}(?:\.[0-9]{3}){1,4})", value):
                raise App1Error("Số tiền phải là số nguyên, ví dụ 10.000.000.")
            value = value.replace(".", "")
        body[key] = value

    missing = [key for key, field in allowed.items() if field.get("required") and key not in body]
    if missing:
        raise App1Error("Thiếu trường bắt buộc: " + ", ".join(missing))
    return {**body, "is_preview": 1, "return_base64": 0}


def image_urls(result):
    if result.get("is_preview") is not True:
        raise App1Error("App1 chưa xác nhận kết quả là ảnh xem trước.")
    urls = result.get("image_urls") or [result.get("image_url")]
    if not all(isinstance(url, str) and urlsplit(url).scheme == "https" and urlsplit(url).hostname
               for url in urls):
        raise App1Error("App1 chưa trả đường dẫn ảnh HTTPS hợp lệ.")
    return urls


def register(app):
    app.add_handler(CommandHandler(["app1mau", "app1schema", "app1preview"], handle_app1))


async def handle_app1(update, context):
    message = update.effective_message
    token, _, arguments = message.text.partition(" ")
    command = token[1:].split("@", 1)[0].lower()
    usage = {
        "app1mau": "/app1mau transfer",
        "app1schema": "/app1schema transfer SLUG",
        "app1preview": '/app1preview transfer SLUG money=10.000.000 "content=Du lieu minh hoa"',
    }
    api_key = os.getenv("APP1_API_KEY")
    if not api_key:
        await message.reply_text("Chưa cấu hình APP1_API_KEY trong GitHub Actions Secrets.")
        return
    try:
        args = shlex.split(arguments)
        valid_count = {
            "app1mau": len(args) == 1,
            "app1schema": len(args) == 2,
            "app1preview": len(args) >= 2,
        }[command]
        if not valid_count or args[0] not in TYPES:
            await message.reply_text(usage[command])
            return
        async with httpx.AsyncClient(
            base_url=BASE_URL, headers={"X-API-Key": api_key}, timeout=20
        ) as client:
            kind = args[0]
            if command == "app1mau":
                catalog = await request(client, f"/catalog/{kind}")
                lines = [f"{item['slug']} — {item.get('name', '')}" for item in catalog]
                await message.reply_text(("\n".join(lines) or "Danh mục chưa có mẫu.")[:4000])
                return
            slug = quote(args[1], safe="")
            schema = await request(client, f"/schema/{kind}/{slug}")
            fields = schema["fields"]
            if command == "app1schema":
                lines = [f"{field['name']}: {field.get('label', '')}"
                         + (" (bắt buộc)" if field.get("required") else "") for field in fields]
                await message.reply_text(("\n".join(lines) or "Mẫu chưa có trường nhập.")[:4000])
                return
            if schema.get("repeater"):
                raise App1Error("Mẫu này cần dữ liệu lặp. Chọn một mẫu đơn để thử trong bot.")
            result = await request(client, f"/bills/{kind}/{slug}", preview_body(fields, args[2:]))
            urls = image_urls(result)
        for url in urls:
            await message.reply_photo(url, caption="MINH HỌA · Ảnh xem trước App1")
    except App1Error as error:
        await message.reply_text(str(error))
    except httpx.RequestError:
        await message.reply_text("Không kết nối được App1. Hãy thử lại sau.")
    except (ValueError, TypeError, KeyError, AttributeError):
        await message.reply_text("Không đọc được tham số hoặc dữ liệu App1. Ví dụ: " + usage[command])
