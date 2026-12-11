#!/usr/bin/env python3
"""ربات پست خودکار کانال بله: جمله انگیزشی، تصویر هوش مصنوعی، پست صبحگاهی با تقویم."""

import base64
import datetime
import io
import json
import os
import random
import sys
import time
import urllib.parse

import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QUOTES_FILE = os.path.join(BASE_DIR, "quotes.txt")
OCCASIONS_FILE = os.path.join(BASE_DIR, "occasions.json")
STATE_FILE = os.path.join(BASE_DIR, "state.json")

BOT_TOKEN = (os.environ.get("BOT_TOKEN") or "").strip()
CHANNEL_ID = (os.environ.get("CHANNEL_ID") or "").strip()
CHANNEL_TAG = (os.environ.get("CHANNEL_TAG") or "@NewsBig").strip()

IMAGE_WIDTH = 1024
IMAGE_HEIGHT = 512
HORDE_URL = "https://aihorde.net/api/v2"
HORDE_ANON_KEY = "0000000000"
HORDE_BUDGET_SECONDS = 210
CAPTION_LIMIT = 1024
TEHRAN_TZ = datetime.timezone(datetime.timedelta(hours=3, minutes=30))
MORNING_HOUR_IRAN = 6

FOOTER = (
    "\n\n──────────────────\n"
    "   ✨ **به ما بپیوندید** ✨\n"
    "🚀 هر روز پر از انرژی و انگیزه\n"
    "👇 عضویت در کانال ما 👇\n"
    f"💎 **{CHANNEL_TAG}** 💎\n"
    "──────────────────"
)

# هر صحنه: کلیدواژه‌های فارسی و توضیح انگلیسی تصویر
SCENES = [
    (("دوچرخه",), "a person riding a bicycle on an empty mountain road at sunrise, balance and motion"),
    (("شب", "ماه", "ستاره"), "a calm starry night sky with a bright full moon over a quiet landscape"),
    (("صبح", "طلوع", "خورشید", "سپیده"), "a golden sunrise over soft green hills, warm hopeful morning light"),
    (("دریا", "اقیانوس", "موج", "ساحل"), "gentle ocean waves on a beach at sunset, wide calm horizon"),
    (("کوه", "قله", "صعود"), "a hiker reaching a high mountain peak above the clouds at dawn"),
    (("باران",), "rain drops on green leaves and a window, cozy soft light"),
    (("برف", "زمستان"), "fresh snow on pine trees in a quiet forest, soft winter light"),
    (("عشق", "قلب", "دل"), "two warm cups of tea on a wooden table with soft bokeh lights, warm feeling of love"),
    (("آرامش", "سکوت", "استراحت"), "a minimal zen garden with still water and soft pastel light, deep calm"),
    (("شادی", "لبخند", "خنده", "شوق"), "children laughing in a green field in sunlight, pure joy"),
    (("کتاب", "خواندن", "مطالعه"), "an open book on a wooden desk with warm lamp light and a cup of tea"),
    (("راه", "سفر", "مسیر", "قدم"), "a long winding path through green hills toward the horizon, sense of journey"),
    (("درخت", "گل", "بهار", "طبیعت"), "a blooming spring garden with soft morning light and green leaves"),
    (("پرنده", "پرواز", "آسمان", "بال"), "birds flying free in a wide bright sky above open fields"),
    (("شمع", "چراغ", "نور", "روشنایی"), "a single candle glowing in a dark peaceful room, warm light against darkness"),
    (("دوست", "رفیق", "همراه"), "two friends walking together on a country road at golden hour"),
    (("خانواده", "مادر", "پدر", "فرزند", "کودک"), "a warm family moment at home in soft evening light, togetherness"),
    (("مهربان", "محبت", "بخشش", "کمک", "دست"), "hands giving a small green plant to another person, gentle warm light"),
    (("امید", "رؤیا", "رویا", "آرزو"), "a person standing on a cliff watching a bright sunrise, hope and big dreams"),
    (("دعا", "نماز", "خدا", "شکر"), "a peaceful mosque silhouette at sunrise with soft golden light"),
    (("ورزش", "دویدن", "پیاده", "تمرین", "بدن"), "a runner on a park path in early morning light, energy and health"),
    (("کار", "تلاش", "کوشش", "زحمت"), "a craftsman working with focus in a warm workshop, hands and tools"),
    (("شکست", "زمین", "سختی", "سخت"), "a climber getting back up on a rocky slope, determination"),
    (("موفقیت", "پیروزی", "برنده", "افتخار"), "a person standing with raised arms on a summit at sunrise, victory"),
    (("زمان", "ساعت", "وقت"), "an old clock and an hourglass on a wooden table, warm light"),
    (("پول", "سرمایه", "خرج"), "a small plant growing from a jar of coins, growth and savings"),
    (("شهر", "خانه", "پنجره"), "a cozy city window with warm light at dusk, calm street below"),
    (("موسیقی", "آهنگ"), "a guitar resting by a window with soft afternoon light"),
]

DEFAULT_SCENES = [
    "a dreamy wide landscape at golden hour, soft light, peaceful and inspiring",
    "a calm minimal nature scene with warm sunlight, hopeful mood",
    "a beautiful abstract background with soft pastel colors, elegant and calm",
]

STYLE = "photorealistic, cinematic lighting, highly detailed, 4k, no text, no watermark"

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
WEEKDAYS_FA = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
SHAMSI_MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]
HIJRI_MONTHS = [
    "محرم", "صفر", "ربیع‌الاول", "ربیع‌الثانی", "جمادی‌الاول", "جمادی‌الثانی",
    "رجب", "شعبان", "رمضان", "شوال", "ذی‌القعده", "ذی‌الحجه",
]
GREGORIAN_MONTHS = [
    "ژانویه", "فوریه", "مارس", "آوریل", "مه", "ژوئن",
    "ژوئیه", "اوت", "سپتامبر", "اکتبر", "نوامبر", "دسامبر",
]


def to_fa(value):
    return str(value).translate(FA_DIGITS)


def now_tehran():
    return datetime.datetime.now(TEHRAN_TZ)


def load_quotes(path=None):
    path = path or QUOTES_FILE
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        lines = []
    return lines or ["هر روز یک شروع تازه است."]


CATEGORY_FILES = {
    "motivational": "quotes.txt",
    "facts": "facts.txt",
    "health": "health.txt",
    "poetry": "poetry.txt",
    "tech": "tech.txt",
    "business": "business.txt",
    "family": "family.txt",
    "nature": "nature.txt",
    "night": "night.txt",
}

POST_PLAN = {
    6: ("morning", "motivational"),
    8: ("hourly", "motivational"),
    10: ("hourly", "facts"),
    12: ("hourly", "health"),
    14: ("hourly", "poetry"),
    16: ("hourly", "tech"),
    18: ("hourly", "business"),
    20: ("hourly", "family"),
    22: ("hourly", "nature"),
    0: ("hourly", "night"),
}


def load_all_state():
    state = {}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            state = json.load(f)
    except Exception:
        state = {}
    if "files" not in state:
        old = state
        state = {"files": {}}
        if isinstance(old.get("order"), list):
            state["files"]["quotes.txt"] = {
                "order": old["order"],
                "position": old.get("position", 0),
            }
    state.setdefault("files", {})
    return state


def save_all_state(state):
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f)
        return True
    except Exception as exc:
        print(f"⚠️ ذخیره وضعیت: {exc}")
        return False


def load_state_for(filename, count):
    all_state = load_all_state()
    entry = all_state["files"].get(filename, {})
    order = entry.get("order")
    if not isinstance(order, list) or sorted(order) != list(range(count)):
        order = list(range(count))
        random.shuffle(order)
        entry = {"order": order, "position": 0}
    position = entry.get("position", 0)
    if not isinstance(position, int) or position < 0 or position > count:
        position = 0
    return all_state, {"order": order, "position": position}


def pick_quote_for(filename, quotes):
    all_state, entry = load_state_for(filename, len(quotes))
    order = entry["order"]
    position = entry["position"]
    if position >= len(order):
        print(f"🔄 {filename}: همه استفاده شدند؛ دور جدید.")
        order = list(range(len(quotes)))
        random.shuffle(order)
        position = 0
    quote = quotes[order[position]]
    new_entry = {"order": order, "position": position + 1}
    all_state["files"][filename] = new_entry
    return quote, all_state


TEXT_URL = "https://text.pollinations.ai"
SCENE_INSTRUCTION = (
    "Describe one simple, concrete, photographic scene in at most 20 words "
    "that illustrates this Persian quote. Reply with the scene only, no introduction. Quote: "
)


def describe_scene(quote):
    """معنای جمله را به یک صحنه عکاسی انگلیسی کوتاه تبدیل می‌کند."""
    url = f"{TEXT_URL}/{urllib.parse.quote(SCENE_INSTRUCTION + quote)}"
    for attempt in range(1, 3):
        try:
            response = requests.get(url, timeout=45)
            text = " ".join((response.text or "").split())
            lowered = text.lower()
            if response.status_code != 200 or "45 seconds" in lowered or "limit reached" in lowered:
                print(f"⚠️ متن‌ساز (تلاش {attempt}): محدودیت سرویس")
                time.sleep(46)
                continue
            if 15 <= len(text) <= 220 and "http" not in lowered:
                return text
            print(f"⚠️ متن‌ساز پاسخ نامعتبر: {text[:80]}")
        except Exception as exc:
            print(f"⚠️ خطای متن‌ساز: {exc}")
        time.sleep(10)
    return None


def score_scene(quote, keywords):
    return sum(quote.count(k) for k in keywords)


def build_image_prompt(quote, extra=""):
    """اول معنی جمله به صحنه تبدیل می‌شود؛ اگر نشد، از کلیدواژه‌ها."""
    scene = describe_scene(quote)
    if scene:
        print(f"📝 صحنه از معنی جمله: {scene}")
        parts = [scene]
        if extra:
            parts.insert(0, extra)
    else:
        print("↩️ صحنه از کلیدواژه‌ها ساخته می‌شود.")
        ranked = sorted(
            ((score_scene(quote, kws), index) for index, (kws, _) in enumerate(SCENES)),
            reverse=True,
        )
        parts = [SCENES[index][1] for score, index in ranked[:2] if score > 0]
        if not parts:
            parts = [random.choice(DEFAULT_SCENES)]
        if extra:
            parts.insert(0, extra)
    return ", ".join(parts) + ", " + STYLE


def to_jpeg(image_bytes):
    """Bale فقط JPEG و PNG را می‌پذیرد؛ خروجی WebP را به JPEG تبدیل می‌کند."""
    if not image_bytes or image_bytes[:3] == b"\xff\xd8\xff":
        return image_bytes
    try:
        from PIL import Image

        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        output = io.BytesIO()
        image.save(output, "JPEG", quality=90)
        return output.getvalue()
    except Exception as exc:
        print(f"⚠️ تبدیل تصویر: {exc}")
        return None


def fetch_image_horde(prompt, budget=HORDE_BUDGET_SECONDS):
    """سرویس جایگزین: AI Horde با کلید ناشناس و بدون ثبت‌نام."""
    headers = {"apikey": HORDE_ANON_KEY}
    payload = {
        "prompt": prompt,
        "params": {"width": 768, "height": 384, "steps": 20, "n": 1},
        "nsfw": False,
        "censor_nsfw": True,
        "trusted_workers": False,
    }
    try:
        submit = requests.post(
            f"{HORDE_URL}/generate/async", json=payload, headers=headers, timeout=30
        )
        job_id = submit.json().get("id")
    except Exception as exc:
        print(f"⚠️ Horde ارسال نشد: {exc}")
        return None
    if not job_id:
        print(f"⚠️ Horde پاسخ نامعتبر: {submit.text[:200]}")
        return None

    print(f"🎨 Horde صف: {job_id}")
    deadline = time.time() + budget
    while time.time() < deadline:
        try:
            check = requests.get(
                f"{HORDE_URL}/generate/check/{job_id}", headers=headers, timeout=20
            ).json()
        except Exception:
            check = {}
        if check.get("faulted"):
            print("⚠️ Horde خطا داد.")
            return None
        if check.get("done"):
            break
        time.sleep(10)
    else:
        print("⚠️ Horde در زمان مجاز تمام نشد.")
        return None

    try:
        status = requests.get(
            f"{HORDE_URL}/generate/status/{job_id}", headers=headers, timeout=30
        ).json()
        generations = status.get("generations") or []
        if not generations:
            print(f"⚠️ Horde تصویر نداد: {status.get('message', '')}")
            return None
        image = generations[0].get("img") or ""
        if image.startswith("http"):
            data = requests.get(image, timeout=90).content
        else:
            data = base64.b64decode(image)
        if len(data) > 5000:
            return to_jpeg(data)
    except Exception as exc:
        print(f"⚠️ Horde دانلود تصویر: {exc}")
    return None


def fetch_image(prompt, retries=2):
    encoded = urllib.parse.quote(prompt)
    for attempt in range(1, retries + 1):
        seed = random.randint(100000, 999999)
        # سرویس رایگان Pollinations فقط بدون پارامتر مدل پاسخ می‌دهد.
        url = (
            f"https://image.pollinations.ai/prompt/{encoded}"
            f"?width={IMAGE_WIDTH}&height={IMAGE_HEIGHT}&nologo=true&seed={seed}"
        )
        try:
            response = requests.get(url, timeout=60)
            if response.status_code == 200 and len(response.content) > 5000:
                return response.content
            print(f"⚠️ تصویر (تلاش {attempt}): کد {response.status_code}")
        except Exception as exc:
            print(f"⚠️ خطای شبکه تصویر (تلاش {attempt}): {exc}")
        time.sleep(8 * attempt)

    print("🔁 سرویس دوم (AI Horde) را امتحان می‌کنم.")
    return fetch_image_horde(prompt)


def load_occasions():
    try:
        with open(OCCASIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def date_parts(dt):
    """تاریخ شمسی، قمری و میلادی را برمی‌گرداند."""
    shamsi = hijri = None
    try:
        import jdatetime

        j = jdatetime.date.fromgregorian(date=dt.date())
        shamsi = {
            "weekday": WEEKDAYS_FA[j.weekday()],
            "day": j.day,
            "month": SHAMSI_MONTHS[j.month - 1],
            "year": j.year,
            "key": f"{j.month:02d}-{j.day:02d}",
        }
    except Exception as exc:
        print(f"⚠️ خطای تاریخ شمسی: {exc}")

    try:
        from hijridate import Gregorian as HijriGregorian

        h = HijriGregorian(dt.year, dt.month, dt.day).to_hijri()
        hijri = {
            "day": h.day,
            "month": HIJRI_MONTHS[h.month - 1],
            "year": h.year,
            "key": f"{h.month:02d}-{h.day:02d}",
        }
    except Exception as exc:
        print(f"⚠️ خطای تاریخ قمری: {exc}")

    gregorian = {
        "day": dt.day,
        "month": GREGORIAN_MONTHS[dt.month - 1],
        "year": dt.year,
    }
    return shamsi, hijri, gregorian


def build_morning_text(quote, dt):
    shamsi, hijri, gregorian = date_parts(dt)
    occasions = load_occasions()
    found = []

    lines = ["☀️ **صبح بخیر**", ""]
    if shamsi:
        lines.append(
            f"📅 {shamsi['weekday']} {to_fa(shamsi['day'])} "
            f"{shamsi['month']} {to_fa(shamsi['year'])}"
        )
        name = occasions.get("shamsi", {}).get(shamsi["key"])
        if name:
            found.append(name)
    if hijri:
        lines.append(
            f"🌙 {to_fa(hijri['day'])} {hijri['month']} {to_fa(hijri['year'])}"
        )
        name = occasions.get("hijri", {}).get(hijri["key"])
        if name:
            found.append(name)
    lines.append(
        f"🗓 {to_fa(gregorian['day'])} {gregorian['month']} {to_fa(gregorian['year'])}"
    )

    if found:
        lines += ["", "✨ **مناسبت امروز:**"] + [f"• {item}" for item in found]

    lines += ["", f"🌱 «{quote}»"]
    return "\n".join(lines)


def build_hourly_text(quote):
    return f"🌱 **{quote}**"


def trim_caption(caption):
    text = caption + FOOTER
    if len(text) <= CAPTION_LIMIT:
        return text
    room = CAPTION_LIMIT - len(FOOTER) - 3
    return caption[:room] + "..." + FOOTER


def api_call(method, payload=None, files=None, attempts=3):
    url = f"https://tapi.bale.ai/bot{BOT_TOKEN}/{method}"
    for attempt in range(1, attempts + 1):
        try:
            if files:
                response = requests.post(url, data=payload, files=files, timeout=60)
            else:
                response = requests.post(url, json=payload, timeout=60)
            if response.status_code == 200:
                try:
                    result = response.json()
                except ValueError:
                    result = {}
                if result.get("ok"):
                    return True
                print(f"⚠️ بله {method}: {result.get('description', response.text[:200])}")
                continue
            print(f"⚠️ بله {method}: کد {response.status_code} - {response.text[:200]}")
        except Exception as exc:
            print(f"⚠️ خطای شبکه بله: {exc}")
        time.sleep(5)
    return False


def send_text(text):
    if api_call("sendMessage", {"chat_id": CHANNEL_ID, "text": text, "parse_mode": "Markdown"}):
        return True
    return api_call("sendMessage", {"chat_id": CHANNEL_ID, "text": text})


def send_photo(image_bytes, caption):
    if not image_bytes:
        return send_text(caption)
    files = {"photo": ("image.jpg", image_bytes)}
    data = {"chat_id": CHANNEL_ID, "caption": caption, "parse_mode": "Markdown"}
    if api_call("sendPhoto", data, files=files):
        return True
    return send_text(caption)


def main():
    args = [a.lower() for a in sys.argv[1:]]
    dry_run = "dry" in args

    if not dry_run and (not BOT_TOKEN or not CHANNEL_ID):
        print("❌ BOT_TOKEN یا CHANNEL_ID تنظیم نشده است.")
        return 1
    mode = next((a for a in args if a in ("hourly", "morning", "auto")), "auto")
    dt = now_tehran()

    if mode == "auto":
        mode = "morning" if dt.hour == MORNING_HOUR_IRAN else "hourly"

    planned_mode, planned_category = POST_PLAN.get(dt.hour, ("hourly", "motivational"))
    if mode == "morning":
        category = "motivational"
    elif mode == "hourly" and dt.hour in POST_PLAN:
        category = planned_category
    else:
        category = "motivational"

    filename = CATEGORY_FILES.get(category, "quotes.txt")
    filepath = os.path.join(BASE_DIR, filename)
    quotes = load_quotes(filepath)
    quote, all_state = pick_quote_for(filename, quotes)
    print(
        f"🕒 {dt:%Y-%m-%d %H:%M} تهران | حالت: {mode} | دسته: {category} | "
        f"جمله {to_fa(all_state['files'][filename]['position'])} از {to_fa(len(quotes))}"
    )

    if mode == "morning":
        caption = trim_caption(build_morning_text(quote, dt))
        prompt = build_image_prompt(
            quote, extra="a peaceful city at sunrise, warm golden morning light, fresh new day"
        )
    elif category == "night":
        caption = trim_caption(build_hourly_text(quote))
        prompt = build_image_prompt(quote, extra="a calm quiet night sky with soft moonlight, peaceful")
    else:
        caption = trim_caption(build_hourly_text(quote))
        prompt = build_image_prompt(quote)

    print(f"💬 جمله: {quote}")
    print(f"🎨 پرامپت: {prompt}")
    image_bytes = fetch_image(prompt)
    print("🖼 تصویر ساخته شد." if image_bytes else "⚠️ تصویر ساخته نشد؛ فقط متن فرستاده می‌شود.")

    if dry_run:
        if image_bytes:
            with open(os.path.join(BASE_DIR, "sample.jpg"), "wb") as f:
                f.write(image_bytes)
        print("--- متن پیام ---")
        print(caption)
        print("--- پایان ---")
        return 0

    if send_photo(image_bytes, caption):
        save_all_state(all_state)
        print("🎉 پست ارسال شد.")
        return 0
    print("❌ ارسال نشد.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
