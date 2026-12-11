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
    """تبدیل جمله انتزاعی به یک توصیف بصری مشخص"""
    try:
        # ترجمه جمله به انگلیسی
        translated = MyMemoryTranslator(source='fa-IR', target='en-GB').translate(quote)
        print(f"✅ ترجمه: {translated}")
        
        # ساخت پرامپت بصری بر اساس مفهوم
        # برای جمله "بار را زمین بگذارد"، صحنه "فردی با کوله‌پشتی سبک" را می‌سازیم
        prompt = (
            f"A cinematic, emotional scene showing the concept: '{translated}'. "
            "Focus on a specific visual metaphor: a person walking freely and lightly, "
            "having just set down a heavy backpack on the ground. "
            "Soft sunlight, inspirational atmosphere, digital art, high detail."
        )
        return prompt
    except Exception as e:
        print(f"⚠️ خطا در ترجمه (از پرامپت پیش‌فرض استفاده می‌شود): {e}")
        return "A beautiful nature landscape with soft sunlight and a sense of freedom."

def generate_ai_image(quote):
    prompt = get_visual_prompt(quote)
    encoded_prompt = urllib.parse.quote(prompt)
    
    # استفاده از مدل turbo برای سرعت بیشتر و کاهش تایم‌اوت
    random_seed = random.randint(1, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=turbo&seed={random_seed}"
    
    print(f"🎨 در حال ساخت تصویر...")
    try:
        response = requests.get(image_url, timeout=40)
        if response.status_code == 200:
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در تصویر: {e}")
            
    # عکس پیش‌فرض در صورت خطا
    print("⚠️ استفاده از عکس پیش‌فرض...")
    fallback_url = "https://images.unsplash.com/photo-1499209974431-9dddcece7f88?w=1024&h=512&fit=crop"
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
    
    # استفاده از فرمت Markdown به جای HTML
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
        print("🚀 در حال ارسال تصویر و متن به بله...")
        url = f"https://tapi.bale.ai/bot{bot_token}/sendPhoto"
        files = {'photo': ('image.jpg', image_bytes)}
        # پارامتر parse_mode را حذف می‌کنیم یا Markdown می‌گذاریم
        data = {'chat_id': channel_id, 'caption': text, 'parse_mode': 'Markdown'}
        
        response = requests.post(url, data=data, files=files)
        
        if response.status_code == 200:
            print("🎉 پست با تصویر و فرمت درست ارسال شد.")
        else:
            print(f"❌ خطای بله: {response.text}")
            # اگر Markdown هم خطا داد، بدون فرمت می‌فرستیم
            send_text_only(bot_token, channel_id, f"🌱 {quote}\n\n@NewsBig")
    else:
        send_text_only(bot_token, channel_id, text)

def send_text_only(bot_token, channel_id, text):
    url = f"https://tapi.bale.ai/bot{bot_token}/sendMessage"
    payload = {"chat_id": channel_id, "text": text, "parse_mode": "Markdown"}
    response = requests.post(url, json=payload)
    if response.status_code != 200:
        # اگر باز هم خطا داد، کاملاً خام بفرست
        payload.pop("parse_mode", None)
        requests.post(url, json=payload)

if __name__ == "__main__":
    print("--- شروع اجرای ربات ---")
    quote = get_random_quote()
    print(f"💬 جمله: {quote}")
    image_bytes = generate_ai_image(quote)
    send_to_bale(image_bytes, quote)
