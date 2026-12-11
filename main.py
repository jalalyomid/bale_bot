import os
import random
import requests
import urllib.parse
from deep_translator import MyMemoryTranslator

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def get_random_quote():
    try:
        with open("quotes.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            return random.choice(lines) if lines else "هر روز یک شروع تازه است."
    except FileNotFoundError:
        return "زندگی زیباست."

def get_visual_prompt(quote):
    """تبدیل جمله به یک توصیف بصری با سبک تصادفی برای جلوگیری از تکرار"""
    try:
        # ترجمه جمله به انگلیسی
        translated = MyMemoryTranslator(source='fa-IR', target='en-GB').translate(quote)
        print(f"✅ ترجمه: {translated}")
    except Exception as e:
        print(f"⚠️ خطا در ترجمه: {e}")
        translated = "inspiration and hope"

    # لیست سبک‌های مختلف برای تنوع بصری
    styles = [
        "A photorealistic landscape shot",
        "A minimalist abstract digital art piece",
        "A beautiful cinematic fantasy landscape",
        "A 3D rendered conceptual illustration",
        "A soft watercolor painting",
        "A striking black and white photography",
        "A vibrant surreal digital painting"
    ]
    
    # انتخاب یک سبک تصادفی
    chosen_style = random.choice(styles)
    
    # ساخت پرامپت نهایی
    prompt = (
        f"{chosen_style} representing the deep feeling and concept of this quote: "
        f"'{translated}'. Emotional, highly detailed, beautiful composition, no text."
    )
    return prompt

def generate_ai_image(quote):
    prompt = get_visual_prompt(quote)
    encoded_prompt = urllib.parse.quote(prompt)
    
    # اضافه کردن یک Seed تصادفی قوی برای تضمین تولید تصاویر 100٪ متفاوت
    random_seed = random.randint(100000, 999999)
    
    # استفاده از مدل flux برای کیفیت بالاتر (اگر خطا داد به turbo برمی‌گردد)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=flux&seed={random_seed}"
    
    print(f"🎨 در حال ساخت تصویر با سبک تصادفی...")
    try:
        response = requests.get(image_url, timeout=45)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
            
    # عکس پیش‌فرض در صورت خطای شدید
    print("⚠️ استفاده از عکس پیش‌فرض...")
    fallback_url = "https://picsum.photos/1024/512" # لینک تصادفی برای جلوگیری از تکرار
    try:
        response = requests.get(fallback_url, timeout=15)
        if response.status_code == 200:
            return response.content
    except:
        pass
    return None

def send_to_bale(image_bytes, quote):
    bot_token = BOT_TOKEN.strip()
    channel_id = CHANNEL_ID.strip()
    
    footer = (
        "\n\n"
        "──────────────────\n"
        "   ✨ **به ما بپیوندید** ✨\n"
        "🚀 هر روز پر از انرژی و انگیزه\n"
        "👇 عضویت در کانال ما 👇\n"
        "💎 **@NewsBig** 💎\n"
        "──────────────────"
    )
    
    text = f"🌱 **{quote}**{footer}"
    
    if image_bytes:
        print("🚀 در حال ارسال به بله...")
        url = f"https://tapi.bale.ai/bot{bot_token}/sendPhoto"
        files = {'photo': ('image.jpg', image_bytes)}
        data = {'chat_id': channel_id, 'caption': text, 'parse_mode': 'Markdown'}
        
        response = requests.post(url, data=data, files=files)
        
        if response.status_code == 200:
            print("🎉 پست با موفقیت ارسال شد.")
        else:
            print(f"❌ خطای بله: {response.text}")
            send_text_only(bot_token, channel_id, f"🌱 {quote}\n\n@NewsBig")
    else:
        send_text_only(bot_token, channel_id, text)

def send_text_only(bot_token, channel_id, text):
    url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
    payload = {"chat_id": channel_id, "text": text, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload)
    if response.status_code != 200:
        payload.pop("parse_mode", None)
        requests.post(url, json=payload)

if __name__ == "__main__":
    print("--- شروع اجرای ربات ---")
    quote = get_random_quote()
    print(f"💬 جمله: {quote}")
    image_bytes = generate_ai_image(quote)
    send_to_bale(image_bytes, quote)
