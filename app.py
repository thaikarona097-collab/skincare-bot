import os
import requests
import pytz
from datetime import datetime
from flask import Flask, render_template, jsonify
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "7812381964:AAGQ7VjwHEK4TAmrYoNEslkULyFtEYDjAy4")
CHAT_ID   = os.environ.get("CHAT_ID",   "2084822508")
API_URL   = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

activity_log = []
stats = {"total_sent": 0, "started": datetime.now().strftime("%Y-%m-%d %H:%M")}

# ── Messages ───────────────────────────────────────────────────────────────────

MORNING = (
    "🌅 <b>Good morning! Time for your skincare ☀️</b>\n"
    "────────────────────────\n\n"
    "<b>Step 1 — Cleanse</b>\n"
    "🧴 BOJ Green Plum Cleanser\n"
    "➜ Massage 30-60 sec, rinse with lukewarm water\n\n"
    "<b>Step 2 — Toner</b>\n"
    "💧 BOJ Glow Replenishing Rice Milk\n"
    "➜ Pat gently onto face with hands\n\n"
    "<b>Step 3 — Repair Essence (NEW)</b>\n"
    "🐌 COSRX Snail Mucin 96% Essence\n"
    "➜ 2-3 drops, press gently. Do NOT rub.\n\n"
    "<b>Step 4 — Vitamin C Serum (NEW) — AM ONLY</b>\n"
    "🍊 BOJ Light On Serum (Centella + Vita C)\n"
    "➜ 2-3 drops, press lightly. Wait 1 min before next.\n"
    "⚠️ Morning ONLY — never use at night!\n\n"
    "<b>Step 5 — Treatment Serum</b>\n"
    "💊 BOJ Glow Serum (Niacinamide + Propolis)\n"
    "➜ Layer over Vitamin C, pat gently\n\n"
    "<b>Step 6 — Moisturize</b>\n"
    "🫙 BOJ Dynasty Cream\n"
    "➜ Press and pat to seal in all layers\n\n"
    "<b>Step 7 — Sunscreen — NEVER SKIP</b>\n"
    "🌞 Numbuzin Sun Essence Filter\n"
    "➜ Apply last. Wait 10 min before makeup.\n\n"
    "────────────────────────\n"
    "⏱ Total: ~10-12 min | Wait 30-60 sec between serums\n"
    "Glow time! 🌸"
)

EVENING_STANDARD = (
    "🌙 <b>Evening skincare time!</b>\n"
    "────────────────────────\n\n"
    "<b>Step 1 — Cleanse</b>\n"
    "🧴 BOJ Green Plum Cleanser\n"
    "➜ Double cleanse if you wore sunscreen or makeup today\n\n"
    "<b>Step 2 — Toner</b>\n"
    "💧 BOJ Glow Replenishing Rice Milk\n"
    "➜ Pat gently as usual\n\n"
    "<b>Step 3 — Repair Essence (NEW)</b>\n"
    "🐌 COSRX Snail Mucin 96% Essence\n"
    "➜ 2-3 drops, press gently. Do NOT rub.\n\n"
    "<b>Step 4 — Treatment Serum</b>\n"
    "💊 BOJ Glow Serum (Niacinamide + Propolis)\n"
    "➜ No Vitamin C at night — niacinamide serum only\n\n"
    "<b>Step 5 — Moisturize</b>\n"
    "🫙 BOJ Dynasty Cream\n"
    "➜ Apply generously — skin repairs overnight!\n\n"
    "────────────────────────\n"
    "Sweet dreams and happy skin! 🌸"
)

EVENING_EXFOLIANT = (
    "🌙 <b>Evening skincare — PHA Exfoliant Night!</b>\n"
    "────────────────────────\n"
    "⚠️ <b>Exfoliant night (Tue and Fri only)</b>\n\n"
    "<b>Step 1 — Cleanse</b>\n"
    "🧴 BOJ Green Plum Cleanser\n\n"
    "<b>Step 2 — Exfoliate (NEW) — PM ONLY</b>\n"
    "🍑 Axis-Y PHA Resurfacing Glow Peel\n"
    "➜ Apply on dry face. Leave 5-10 min, then rinse FULLY.\n"
    "⚠️ Do NOT leave overnight! Skip Rice Milk before this step.\n\n"
    "<b>Step 3 — Toner</b>\n"
    "💧 BOJ Glow Replenishing Rice Milk\n"
    "➜ Apply AFTER rinsing the peel to rehydrate\n\n"
    "<b>Step 4 — Repair Essence (NEW)</b>\n"
    "🐌 COSRX Snail Mucin 96% Essence\n"
    "➜ Extra important tonight! Soothes exfoliated skin.\n\n"
    "<b>Step 5 — Treatment Serum</b>\n"
    "💊 BOJ Glow Serum (Niacinamide + Propolis)\n\n"
    "<b>Step 6 — Moisturize</b>\n"
    "🫙 BOJ Dynasty Cream\n"
    "➜ Be generous — skin drinks up moisture after exfoliation!\n\n"
    "────────────────────────\n"
    "Baby smooth skin incoming! 🌸"
)

EVENING_MASK = (
    "🌙 <b>Evening skincare — Mugwort Mask Saturday!</b>\n"
    "────────────────────────\n"
    "🌿 <b>Weekly mask night</b>\n\n"
    "<b>Step 1 — Cleanse</b>\n"
    "🧴 BOJ Green Plum Cleanser\n\n"
    "<b>Step 2 — Mugwort Mask</b>\n"
    "🌿 Axis-Y Mugwort Pore Clarifying Wash Off Pack\n"
    "➜ Apply on clean dry face. Leave 10-15 min, rinse off.\n"
    "⚠️ Do NOT use on the same night as PHA Peel!\n\n"
    "<b>Step 3 — Toner</b>\n"
    "💧 BOJ Glow Replenishing Rice Milk\n\n"
    "<b>Step 4 — Repair Essence (NEW)</b>\n"
    "🐌 COSRX Snail Mucin 96% Essence\n\n"
    "<b>Step 5 — Treatment Serum</b>\n"
    "💊 BOJ Glow Serum (Niacinamide + Propolis)\n\n"
    "<b>Step 6 — Moisturize</b>\n"
    "🫙 BOJ Dynasty Cream\n\n"
    "────────────────────────\n"
    "Pores: handled. Glow: loading... 🌸"
)

WEEKLY_SUMMARY = (
    "📅 <b>Your skincare week ahead!</b>\n"
    "────────────────────────\n"
    "Mon — Standard PM\n"
    "Tue — PHA Exfoliant PM\n"
    "Wed — Standard PM\n"
    "Thu — Standard PM\n"
    "Fri — PHA Exfoliant PM\n"
    "Sat — Mugwort Mask PM\n"
    "Sun — Standard PM (rest day)\n\n"
    "<b>Reminders:</b>\n"
    "- Vitamin C = morning ONLY\n"
    "- PHA Peel = evening ONLY, never same night as Mugwort\n"
    "- Sunscreen every morning — no exceptions!\n"
    "- Wait 30-60 sec between each serum layer\n\n"
    "Glow era in progress! 🌸"
)

# ── Telegram helper ────────────────────────────────────────────────────────────

def send(message: str, label: str = "Scheduled"):
    try:
        resp = requests.post(API_URL, json={
            "chat_id":    CHAT_ID,
            "text":       message,
            "parse_mode": "HTML",
        }, timeout=10)
        success = resp.status_code == 200
        entry = {
            "time":    datetime.now().strftime("%b %d, %H:%M"),
            "label":   label,
            "status":  "sent" if success else "failed",
            "detail":  "OK" if success else resp.text[:120],
        }
        activity_log.insert(0, entry)
        if len(activity_log) > 50:
            activity_log.pop()
        if success:
            stats["total_sent"] += 1
        return success, entry["detail"]
    except Exception as e:
        entry = {
            "time":   datetime.now().strftime("%b %d, %H:%M"),
            "label":  label,
            "status": "failed",
            "detail": str(e)[:120],
        }
        activity_log.insert(0, entry)
        return False, str(e)

def evening_job():
    day = datetime.now().weekday()
    if day in (1, 4):
        send(EVENING_EXFOLIANT, "PM — Exfoliant")
    elif day == 5:
        send(EVENING_MASK, "PM — Mugwort Mask")
    else:
        send(EVENING_STANDARD, "PM — Standard")

# ── Scheduler ─────────────────────────────────────────────────────────────────

scheduler = BackgroundScheduler(timezone=pytz.timezone("Asia/Phnom_Penh"))
scheduler.add_job(lambda: send(MORNING, "AM — Morning"), "cron", hour=7,  minute=0)
scheduler.add_job(evening_job,                            "cron", hour=22, minute=0)
scheduler.add_job(lambda: send(WEEKLY_SUMMARY, "Weekly Summary"), "cron", day_of_week="mon", hour=7, minute=10)
scheduler.start()

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    day = datetime.now().weekday()
    day_names = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    if day in (1, 4):
        tonight = "PHA Exfoliant"
        tonight_color = "amber"
    elif day == 5:
        tonight = "Mugwort Mask"
        tonight_color = "sage"
    else:
        tonight = "Standard"
        tonight_color = "blush"

    schedule_week = []
    for i, name in enumerate(day_names):
        if i in (1, 4):
            rtype, rcolor = "Exfoliant", "amber"
        elif i == 5:
            rtype, rcolor = "Mugwort", "sage"
        else:
            rtype, rcolor = "Standard", "blush"
        schedule_week.append({"day": name[:3], "type": rtype, "color": rcolor, "today": i == day})

    return render_template("index.html",
        today=day_names[day],
        tonight=tonight,
        tonight_color=tonight_color,
        schedule_week=schedule_week,
        logs=activity_log[:10],
        stats=stats,
        now=datetime.now().strftime("%B %d, %Y"),
    )

@app.route("/api/send-test", methods=["POST"])
def send_test():
    ok, detail = send("🌸 <b>Test notification!</b>\nYour skincare bot dashboard is live and working perfectly. Glow on! ✨", "Test")
    return jsonify({"success": ok, "detail": detail})

@app.route("/api/status")
def status():
    return jsonify({
        "online": True,
        "total_sent": stats["total_sent"],
        "started": stats["started"],
        "log_count": len(activity_log),
        "last": activity_log[0] if activity_log else None,
    })

@app.route("/api/logs")
def logs():
    return jsonify(activity_log[:20])

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
