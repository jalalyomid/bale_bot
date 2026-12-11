import os
import urllib.parse
import feedparser
import requests

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def get_latest_news():
    # دریافت آخرین خبر از فید RSS سایت زومیت
    feed_url = "https://www.zoomit.ir/feed/"
    feed = feedparser.parse(feed_url)
    
    if not feed.entries:
        return None, None
        
    latest = feed.entries[0]
    # حذف تگ‌های HTML از عنوان خبر (اگر وجود داشته باشد)
    import re
    clean_title = re.sub('<[^<]+>', '', latest.title)
    return clean_title, latest.link

def build_image_url(title):
    # ساخت پرامپت برای هوش مصنوعی و انکود کردن آن برای URL
    prompt = f"A high-quality, modern, and relevant illustration for a news article titled: '{title}'. Style: digital art, clean, vibrant."
    encoded_prompt = urllib.parse.quote(prompt)
    # استفاده از سرویس رایگان Pollinations
    return f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true"

def send_to_bale(image_url, text):
    bot_token = BOT_TOKEN.strip()
    channel_id = CHANNEL_ID.strip()
    
    # اگر عکس ساخته شد، با sendPhoto می‌فرستیم
    if image_url:
        url = f"https://tapi.bale.ai/bot{bot_token}/sendPhoto"
        payload = {
            "chat_id": channel_id,
            "photo": image_url,
            "caption": text
        }
        response = requests.post(url, json=payload)
        
        # اگر ارسال عکس خطا داد، با sendMessage فقط متن را می‌فرستیم
        if response.status_code != 200:
            print(f"⚠️ خطا در ارسال عکس ({response.status_code}). تلاش برای ارسال فقط متن...")
            image_url = None # برای مرحله بعد
            
    # اگر عکسی وجود نداشت یا ارسال عکس شکست خورد، فقط متن می‌فرستیم
    if not image_url:
        url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": channel_id,
            "text": text
        }
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            print("✅ متن بدون عکس با موفقیت ارسال شد.")
        else:
            print(f"❌ خطای بله در ارسال متن: {response.text}")

def main():
    print("--- شروع اجرای ربات ---")
    
    title, link = get_latest_news()
    
    if not title:
        print("❌ دریافت خبر با خطا مواجه شد یا خبری یافت نشد.")
        return
        
    print(f"📰 خبر دریافت شد: {title[:40]}...")
    
    text = f"📰 <b>{title}</b>\n\n🔗 <a href='{link}'>ادامه مطلب</a>"
    print("🎨 در حال ساخت تصویر با هوش مصنوعی...")
    
    image_url = build_image_url(title)
    
    print("🚀 در حال ارسال به کانال بله...")
    send_to_bale(image_url, text)

if __name__ == "__main__":
    main()
