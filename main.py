import asyncio
import os
from balenova import Client

# خواندن توکن و آیدی از Secrets گیت‌هاب
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

async def send_test_post():
    print("--- شروع بررسی تنظیمات ---")
    
    # ۱. بررسی اینکه آیا متغیرها به کد رسیده‌اند یا نه
    if not BOT_TOKEN:
        print("❌ خطا: مقدار BOT_TOKEN خالی است! تنظیمات Secrets در گیت‌هاب را بررسی کنید.")
        return
    if not CHANNEL_ID:
        print("❌ خطا: مقدار CHANNEL_ID خالی است! تنظیمات Secrets در گیت‌هاب را بررسی کنید.")
        return
        
    print(f"✅ توکن دریافت شد (طول توکن: {len(BOT_TOKEN)} کاراکتر).")
    print(f"✅ آیدی کانال دریافت شد: {CHANNEL_ID}")
    
    # ۲. تلاش برای اتصال و ارسال پیام
    print("در حال تلاش برای ارسال پیام به بله...")
    app = Client(BOT_TOKEN)
    
    try:
        # ارسال پیام بدون پارامتر parse_mode (چون balenova آن را قبول نمی‌کند)
        await app.send_message(
            CHANNEL_ID, 
            "🤖 این یک پیام تستی است. اگر این را می‌بینید یعنی اتصال ربات و کانال درست است!"
        )
        print("🎉 پیام تست با موفقیت در کانال ارسال شد.")
        
    except Exception as e:
        print(f"❌ خطای بله: {e}")
        
        # راهنمایی برای فهمیدن نوع خطا
        if "401" in str(e):
            print("\n👉 راهنمایی: خطای 401 یعنی توکن شما معتبر نیست. حتماً از BotFather یک توکن جدید (Revoke) بگیرید و در Secrets جایگزین کنید.")
        elif "peer" in str(e) or "chat" in str(e):
            print("\n👉 راهنمایی: آیدی کانال اشتباه است. باید از آیدی عددی استفاده کنید که با علامت منفی شروع می‌شود (مثلاً -100123456789).")

if __name__ == "__main__":
    asyncio.run(send_test_post())
