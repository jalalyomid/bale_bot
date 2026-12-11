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

def build_smart_prompt(quote):
    """ترجمه جمله و اضافه کردن کلمات کلیدی بصری برای هوش مصنوعی"""
    try:
        print("🌐 در حال ترجمه جمله...")
        # ترجمه به انگلیسی
        translated = MyMemoryTranslator(source='fa-IR', target='en-GB').translate(quote)
        print(f"✅ ترجمه: {translated}")
    except Exception as e:
        print(f"⚠️ خطا در ترجمه: {e}")
        translated = "peace and inspiration"

    # پایه پرامپت
    prompt = f"A stunning, highly detailed digital artwork representing the concept: '{translated}'. High quality, cinematic, beautiful lighting."

    # 🧠 سیستم تشخیص کلمات کلیدی (برای تطابق 100٪ عکس با متن)
    quote_lower = quote
    if "شب" in quote_lower:
        prompt += " The scene must be at night, with moonlight and a dark starry sky."
    if "صبح" in quote_lower or "روز" in quote_lower:
        prompt += " The scene must be in the morning, with sunrise and bright golden sunlight."
    if "باران" in quote_lower:
        prompt += " The scene must have rain, water drops, and a cozy atmosphere."
    if "دریا" in quote_lower or "اقیانوس" in quote_lower:
        prompt += " The scene must feature a beautiful ocean or sea waves."
    if "کوه" in quote_lower or "قله" in quote_lower:
        prompt += " The scene must feature majestic mountains."
    if "عشق" in quote_lower or "قلب" in quote_lower:
        prompt += " The scene should have a warm, romantic, and glowing atmosphere."
    if "آرامش" in quote_lower or "استراحت" in quote_lower:
        prompt += " The scene should feel incredibly peaceful, quiet, and relaxing."

    return prompt

def generate_ai_image(quote):
    prompt = build_smart_prompt(quote)
    encoded_prompt = urllib.parse.quote(prompt)
    
    # ساخت Seed تصادفی برای جلوگیری از تکرار
    random_seed = random.randint(100000, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=flux&seed={random_seed}"
    
    print(f"🎨 در حال نقاشی تصویر با کلمات کلیدی...")
    try:
        response = requests.get(image_url, timeout=45)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
            
    # عکس پیش‌فرض
    fallback_url = "https://picsum.photos/1024/512"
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
