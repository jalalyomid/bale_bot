import os
import requests

# خواندن توکن و آیدی از Secrets
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def send_direct_message():
    print("--- شروع بررسی ---")
    
    if not BOT_TOKEN or not CHANNEL_ID:
        print("❌ خطا: متغیرها خالی هستند!")
        return

    # پاک کردن فاصله‌های احتمالی اضافی از ابتدا و انتهای توکن
    bot_token = BOT_TOKEN.strip()
    channel_id = CHANNEL_ID.strip()

    print(f"طول توکن: {len(bot_token)}") # اگر در گیت‌هاب فاصله افتاده باشد، طول بیشتر می‌شود

    # آدرس مستقیم API بله برای ارسال پیام
    url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
    
    # داده‌هایی که قرار است ارسال شوند
    payload = {
        "chat_id": channel_id,
        "text": "🤖 این پیام تستِ مستقیم است. اگر این را می‌بینید، یعنی مشکل از کتابخانه بود و حالا حل شده است!"
    }

    print("در حال ارسال درخواست به بله...")
    response = requests.post(url, json=payload)

    # بررسی نتیجه
    if response.status_code == 200:
        print("🎉 عالی! پیام با موفقیت ارسال شد.")
        print(f"پاسخ بله: {response.text}")
    else:
        print(f"❌ خطای بله! کد وضعیت: {response.status_code}")
        print(f"متن خطا: {response.text}")
        
        if response.status_code == 401:
            print("\n👉 هنوز خطای 401 است! یعنی توکنی که در گیت‌هاب ذخیره کردید با توکنی که در مرورگر تست کردید فرق دارد. لطفاً دوباره در Secrets آپدیت کنید.")
        elif response.status_code == 400:
            print("\n👉 خطای 400 یعنی آیدی کانال اشتباه است یا ربات در کانال ادمین نیست.")

if __name__ == "__main__":
    send_direct_message()
