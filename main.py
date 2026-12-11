import os
import random
import requests
import urllib.parse
from deep_translator import GoogleTranslator

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def get_random_quote():
    try:
        with open("quotes.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            if not lines:
                return "هر روز یک شروع تازه است."
            return random.choice(lines)
    except FileNotFoundError:
        return "زندگی زیباست."

def generate_ai_image(quote):
    # ۱. ترجمه جمله فارسی به انگلیسی برای هوش مصنوعی
    try:
        print("🌐 در حال ترجمه جمله برای هوش مصنوعی...")
        translated_text = GoogleTranslator(source='fa', target='en').translate(quote)
    except Exception as e:
        print(f"⚠️ خطا در ترجمه: {e}")
        translated_text = "inspiration and hope" # اگر ترجمه نشد، یک کلمه پیش‌فرض

    # ۲. ساخت پرامپت (دستور) بر اساس مفهوم جمله
    prompt = f"A beautiful, cinematic, inspiring illustration representing the concept of: '{translated_text}'. High quality, vibrant colors, emotional, digital art."
    encoded_prompt = urllib.parse.quote(prompt)
    
    # ۳. اضافه کردن Seed تصادفی برای جلوگیری از تکراری شدن عکس‌ها
    random_seed = random.randint(1, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=flux&seed={random_seed}"
    
    print(f"🎨 در حال ساخت تصویر برای مفهوم: {translated_text[:30]}...")
    try:
        # دانلود عکس
        response = requests.get(image_url, timeout=40)
        if response.status_code == 200:
            return response.content
        return None
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
        return None

def send_to_bale(image_bytes, quote):
    bot_token = BOT_TOKEN.strip()
    channel_id = CHANNEL_ID.strip()
    
    # ✨ طراحی متن پایانی (Footer)
    footer = (
        "\n\n"
        "╭──────────────────╮\n"
        "   ✨ <b>به ما بپیوندید</b> ✨\n"
        "🚀 هر روز پر از انرژی و انگیزه\n"
        "👇 عضویت در کانال ما 👇\n"
        "💎 <b>@NewsBig</b> 💎\n"
        "╰──────────────────╯"
    )
    
    text = f"🌱 <b>{quote}</b>{footer}"
    
    if image_bytes:
        print("🚀 در حال ارسال تصویر و متن به بله...")
        url = f"https://tapi.bale.ai/bot{bot_token}/sendPhoto"
        files = {'photo': ('image.jpg', image_bytes)}
        data = {'chat_id': channel_id, 'caption': text, 'parse_mode': 'HTML'}
        
        response = requests.post(url, data=data, files=files)
        
        if response.status_code == 200:
            print("🎉 پست با تصویر اختصاصی و فوتر ارسال شد.")
        else:
            print(f"❌ خطای بله در ارسال عکس: {response.text}")
            send_text_only(bot_token, channel_id, text)
    else:
        send_text_only(bot_token, channel_id, text)

def send_text_only(bot_token, channel_id, text):
    print("⚠️ ارسال فقط متن (بدون عکس)...")
    url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
    payload = {"chat_id": channel_id, "text": text, "parse_mode": "HTML"}
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        print("✅ متن بدون عکس ارسال شد.")
    else:
        print(f"❌ خطای بله در ارسال متن: {response.text}")

def main():
    print("--- شروع اجرای ربات انگیزشی ---")
    quote = get_random_quote()
    print(f"💬 جمله انتخاب شده: {quote}")
    
    image_bytes = generate_ai_image(quote)
    send_to_bale(image_bytes, quote)

if __name__ == "__main__":
    main()
