import os
import random
import requests
import urllib.parse

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

def get_random_quote():
    try:
        with open("quotes.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            return random.choice(lines) if lines else "هر روز یک شروع تازه است."
    except FileNotFoundError:
        return "زندگی زیباست."

def get_visual_prompt_via_ai(quote):
    """استفاده از هوش مصنوعی متنی برای درک جمله و نوشتن دستور عکس"""
    print("🧠 در حال تحلیل مفهوم جمله توسط هوش مصنوعی...")
    
    # به هوش مصنوعی می‌گوییم چه کار کند
    system_prompt = (
        "You are an expert AI art director. Translate the following Persian quote to English. "
        "Then, write a short, highly descriptive visual scene for an image generator that represents the deep emotional meaning of the quote. "
        "Focus on concrete visual elements (objects, lighting, actions). Do NOT include any text in the image. "
        f"Quote: {quote}"
    )
    
    encoded_prompt = urllib.parse.quote(system_prompt)
    # استفاده از مدل متنی رایگان Pollinations
    text_ai_url = f"https://text.pollinations.ai/{encoded_prompt}?model=mistral"
    
    try:
        response = requests.get(text_ai_url, timeout=20)
        if response.status_code == 200:
            visual_prompt = response.text.strip()
            print(f"✅ هوش مصنوعی این صحنه را پیشنهاد داد: {visual_prompt[:100]}...")
            return visual_prompt
    except Exception as e:
        print(f"⚠️ خطا در هوش مصنوعی متنی: {e}")
        
    return "A beautiful, inspiring, cinematic landscape representing hope and peace"

def generate_ai_image(quote):
    # ۱. گرفتن پرامپت بصری از هوش مصنوعی متنی
    visual_prompt = get_visual_prompt_via_ai(quote)
    encoded_visual_prompt = urllib.parse.quote(visual_prompt)
    
    # ۲. ساخت تصویر بر اساس پرامپت هوش مصنوعی
    random_seed = random.randint(100000, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_visual_prompt}?width=1024&height=512&nologo=true&model=flux&seed={random_seed}"
    
    print(f"🎨 در حال نقاشی تصویر بر اساس تحلیل هوش مصنوعی...")
    try:
        response = requests.get(image_url, timeout=45)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
            
    # عکس پیش‌فرض در صورت خطای شدید
    print("⚠️ استفاده از عکس پیش‌فرض...")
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
