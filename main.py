import os
import random
import requests
import urllib.parse
from flask import Flask, jsonify
import threading
import time

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID")

# --- بخش ربات (همون کد قبلی) ---
def get_random_quote():
    try:
        with open("quotes.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            return random.choice(lines) if lines else "هر روز یک شروع تازه است."
    except FileNotFoundError:
        return "زندگی زیباست."

def build_smart_prompt(quote):
    # ... (همون تابع قبلی بدون تغییر) ...
    pass # اینجا کد قبلی رو قرار بده

def generate_ai_image(quote):
    # ... (همون تابع قبلی بدون تغییر) ...
    pass

def send_to_bale(image_bytes, quote):
    # ... (همون تابع قبلی بدون تغییر) ...
    pass

# --- وب‌سرور برای Render ---
@app.route('/')
def health_check():
    return jsonify({"status": "alive"}), 200

def run_bot():
    # این تابع در یک ترد جداگانه اجرا میشه تا وب‌سرور متوقف نشه
    while True:
        try:
            print("--- شروع اجرای ربات ---")
            quote = get_random_quote()
            print(f"💬 جمله: {quote}")
            image_bytes = generate_ai_image(quote)
            send_to_bale(image_bytes, quote)
            print("⏳ اجرای بعدی ۱ ساعت دیگه...")
            time.sleep(3600) # هر ۱ ساعت اجرا میشه
        except Exception as e:
            print(f"❌ خطا: {e}")
            time.sleep(60)

if __name__ == "__main__":
    # اجرای ربات در پس‌زمینه
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.daemon = True
    bot_thread.start()
    
    # اجرای وب‌سرور (پورت رو Render مشخص می‌کنه)
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)
