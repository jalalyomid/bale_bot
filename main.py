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

def build_smart_prompt(quote):
    """تشخیص کلمات کلیدی و ساخت پرامپت زیبا برای هوش مصنوعی"""
    quote_lower = quote
    
    # کلمات کلیدی و تصاویر اختصاصی آن‌ها
    if "شب" in quote_lower or "ماه" in quote_lower:
        return "A breathtaking, cinematic night sky with bright stars, a glowing moon, and calm peaceful atmosphere, digital art, 8k"
    if "صبح" in quote_lower or "روز" in quote_lower or "خورشید" in quote_lower:
        return "A beautiful, cinematic sunrise with soft golden light shining through a magical forest, inspirational, digital art, 8k"
    if "دریا" in quote_lower or "اقیانوس" in quote_lower or "موج" in quote_lower:
        return "A breathtaking ocean landscape with gentle waves, soft sunset lighting, peaceful and calming, highly detailed, 8k"
    if "کوه" in quote_lower or "قله" in quote_lower:
        return "A majestic mountain peak reaching into the clouds, epic cinematic lighting, inspiring, highly detailed, 8k"
    if "باران" in quote_lower:
        return "A cozy, peaceful scene of rain falling on a window or green leaves, cinematic lighting, highly detailed, 8k"
    if "عشق" in quote_lower or "قلب" in quote_lower:
        return "A warm, romantic atmosphere with glowing lights and soft bokeh, beautiful and inspiring, digital art, 8k"
    if "آرامش" in quote_lower or "استراحت" in quote_lower or "سکوت" in quote_lower:
        return "An incredibly peaceful and minimalist zen landscape, soft pastel colors, calm water, relaxing atmosphere, 8k"
    if "حرکت" in quote_lower or "شادی" in quote_lower or "انرژی" in quote_lower:
        return "A beautiful, vibrant sunrise over a green field, representing energy and joy, bright and uplifting, digital art, 8k"
    
    # پیش‌فرض (اگر هیچ کلمه کلیدی پیدا نشد، یک منظره رویایی و مینیمال بساز)
    default_prompts = [
        "A beautiful abstract aesthetic background, soft pastel colors, minimalist, elegant and inspiring, digital art, 8k",
        "A dreamy cinematic landscape, soft golden hour lighting, peaceful and calming, highly detailed, 8k",
        "A gorgeous minimalist nature scene, gentle sunlight, inspiring and hopeful, high quality"
    ]
    return random.choice(default_prompts)

def generate_ai_image(quote):
    prompt = build_smart_prompt(quote)
    encoded_prompt = urllib.parse.quote(prompt)
    
    # ساخت Seed تصادفی
    random_seed = random.randint(100000, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=flux&seed={random_seed}"
    
    print(f"🎨 در حال ساخت تصویر با هوش مصنوعی (کاملاً مرتبط با متن)...")
    try:
        response = requests.get(image_url, timeout=45)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
            
    # عکس پیش‌فرض در صورت خطا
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
