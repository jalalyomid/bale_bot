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
            if not lines:
                return "هر روز یک شروع تازه است."
            return random.choice(lines)
    except FileNotFoundError:
        return "زندگی زیباست."

def generate_ai_image(quote):
    # ۱. ترجمه با سرویس MyMemory (مقاوم‌تر در برابر بلاک شدن)
    translated_text = quote # پیش‌فرض: خود فارسی
    try:
        print("🌐 در حال ترجمه جمله با MyMemory...")
        translated_text = MyMemoryTranslator(source='fa-IR', target='en-GB').translate(quote)
        print(f"✅ ترجمه شد: {translated_text}")
    except Exception as e:
        print(f"⚠️ خطا در ترجمه (از متن فارسی استفاده می‌کنیم): {e}")

    # ۲. ساخت پرامپت
    prompt = f"A beautiful, cinematic, inspiring illustration representing the concept of: '{translated_text}'. High quality, vibrant colors, emotional, digital art."
    encoded_prompt = urllib.parse.quote(prompt)
    
    # مدل turbo بسیار سریع‌تر است و در گیت‌هاب تایم‌اوت نمی‌شود
    random_seed = random.randint(1, 999999)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=512&nologo=true&model=turbo&seed={random_seed}"
    
    print(f"🎨 در حال ساخت تصویر با هوش مصنوعی...")
    
    try:
        # تلاش برای دریافت عکس از هوش مصنوعی
        response = requests.get(image_url, timeout=30)
        if response.status_code == 200:
            print(f"✅ تصویر با موفقیت ساخته و دانلود شد.")
            return response.content
    except Exception as e:
        print(f"❌ خطای شبکه در ساخت عکس: {e}")
            
    # ۳. اگر هوش مصنوعی خطا داد، یک عکس زیبای پیش‌فرض دانلود می‌کنیم تا پست بدون عکس نماند
    print("⚠️ هوش مصنوعی نتوانست عکس بسازد. دانلود عکس پیش‌فرض طبیعت...")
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
