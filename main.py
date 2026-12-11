import os
import urllib.parse
import feedparser
import requests
import re
import io

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def get_latest_news():
    # دریافت آخرین خبر از فید RSS
    feed_url = "https://www.zoomit.ir/feed/"
    feed = feedparser.parse(feed_url)
    
    if not feed.entries:
        return None, None
        
    latest = feed.entries[0]
    clean_title = re.sub('<[^<]+>', '', latest.title)
    return clean_title, latest.link

def generate_ai_image(title):
    # ساخت پرامپت انگلیسی برای هوش مصنوعی (مدل‌های تصویرساز با انگلیسی بهتر کار می‌کنند)
    prompt = f"A high-quality, modern, and relevant digital art illustration for a news article titled: '{title}'. Clean, vibrant."
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=flux"
    
    print("⬇️ در حال دانلود تصویر از هوش مصنوعی...")
    try:
        # دانلود عکس در پایتون (با تایم‌اوت ۳۰ ثانیه چون ساخت عکس زمان می‌برد)
        response = requests.get(image_url, timeout=30)
        if response.status_code == 200:
            print("✅ تصویر با موفقیت دانلود شد.")
            return response.content # برگرداندن بایت‌های عکس
        else:
            print(f"❌ خطا در دانلود تصویر. کد: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ خطای شبکه در دانلود تصویر: {e}")
        return None

def send_to_bale(image_bytes, text):
    bot_token = BOT_TOKEN.strip()
    channel_id = CHANNEL_ID.strip()
    
    # ۱. اگر عکس دانلود شده بود، آن را آپلود می‌کنیم
    if image_bytes:
        print("🚀 در حال آپلود عکس به بله...")
        url = f"https://tapi.bale.ai/bot{bot_token}/sendPhoto"
        
        # استفاده از multipart/form-data برای آپلود فایل
        files = {'photo': ('image.jpg', image_bytes)}
        data = {'chat_id': channel_id, 'caption': text}
        
        response = requests.post(url, data=data, files=files)
        
        if response.status_code == 200:
            print("🎉 پیام تصویری با موفقیت ارسال شد.")
            return # کار تمام است
        else:
            print(f"❌ خطای بله در آپلود عکس! کد: {response.status_code}")
            print(f"متن خطا: {response.text}") # این خط به ما می‌گوید چرا رد شد
            
    # ۲. اگر عکسی نبود یا آپلود عکس شکست خورد، فقط متن می‌فرستیم
    print("⚠️ ارسال فقط متن (بدون عکس)...")
    url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": channel_id,
        "text": text
    }
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        print("✅ متن با موفقیت ارسال شد.")
    else:
        print(f"❌ خطای بله در ارسال متن: {response.text}")

def main():
    print("--- شروع اجرای ربات ---")
    title, link = get_latest_news()
    
    if not title:
        print("❌ خبری یافت نشد.")
        return
        
    print(f"📰 خبر: {title[:40]}...")
    
    text = f"📰 <b>{title}</b>\n\n🔗 <a href='{link}'>ادامه مطلب</a>"
    
    # دانلود عکس
    image_bytes = generate_ai_image(title)
    
    # ارسال به بله
    send_to_bale(image_bytes, text)

if __name__ == "__main__":
    main()
