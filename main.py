import asyncio
import os
import json
import subprocess
from balenova import Client

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

async def get_news_via_mcp():
    proc = await asyncio.create_subprocess_exec(
        "iran-news-mcp",
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": "nw_latest_all", "arguments": {}}
    }
    stdout, stderr = await proc.communicate((json.dumps(request) + "\n").encode())
    if proc.returncode is not None:
        await proc.wait()
    try:
        response_data = json.loads(stdout.decode())
        content = response_data.get("result", {}).get("content", [])
        if content:
            text_data = content[0].get("text", "{}")
            news_data = json.loads(text_data)
            return news_data.get("items", [])
        return []
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        print(f"خطا در پردازش پاسخ MCP: {e}")
        return []

async def send_post():
    news_items = await get_news_via_mcp()
    if not news_items:
        print("هیچ خبری دریافت نشد.")
        return
    latest_news = news_items[0]
    title = latest_news.get("title", "بدون عنوان")
    link = latest_news.get("url", "")
    message_text = f"📰 **{title}**\n\n🔗 [ادامه مطلب]({link})" if link else f"📰 **{title}**"
    app = Client(BOT_TOKEN)
    try:
        await app.send_message(CHANNEL_ID, message_text, parse_mode="Markdown")
        print(f"✅ خبر ارسال شد: {title[:50]}...")
    except Exception as e:
        print(f"❌ خطا در ارسال: {e}")

if __name__ == "__main__":
    asyncio.run(send_post())
