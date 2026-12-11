import asyncio
import os
from balenova import Client

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

async def send_test_post():
    print("در حال تلاش برای اتصال به بله...")
    app = Client(BOT_TOKEN)
    try:
        # پارامتر parse_mode حذف شد
        await app.send_message(CHANNEL_ID, "🤖 این یک پیام تستی است. اگر این را می‌بینید یعنی اتصال ربات و کانال درست است!")
        print("✅ پیام تست با موفقیت ارسال شد.")
    except Exception as e:
        print(f"❌ خطای بله: {e}")

if __name__ == "__main__":
    asyncio.run(send_test_post())
