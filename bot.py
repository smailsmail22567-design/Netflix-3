import json
import os
import time
import telebot
import config

token = (os.getenv("BOT_TOKEN") or getattr(config, "BOT_TOKEN", "")).strip()
if not token:
    raise RuntimeError("يرجى إضافة BOT_TOKEN في GitHub Secrets أو داخل config.py.")

bot = telebot.TeleBot(token)
user_balances = {}
live_cfg = {}
_last_cfg_check = 0


def load_live_config(force=False):
    global live_cfg, _last_cfg_check
    now = time.time()
    if not force and (now - _last_cfg_check) < 5:
        return live_cfg
    _last_cfg_check = now

    base = {
        "BOT_USERNAME": getattr(config, "BOT_USERNAME", "Tadin"),
        "CURRENCY": getattr(config, "CURRENCY", "USDT"),
        "IS_LIVE": getattr(config, "IS_LIVE", True),
        "MAINTENANCE_MSG": getattr(config, "MAINTENANCE_MSG", "البوت تحت الصيانة حالياً."),
        "DAILY_MINING_RATE": getattr(config, "DAILY_MINING_RATE", 0.02),
        "MIN_WITHDRAWAL": getattr(config, "MIN_WITHDRAWAL", 0.05),
        "WELCOME_BONUS": getattr(config, "WELCOME_BONUS", 0.005),
        "OWNER_ID": str(getattr(config, "OWNER_ID", "")),
        "ADMIN_IDS": getattr(config, "ADMIN_IDS", []),
        "CHANNELS": getattr(config, "CHANNELS", []),
        "TASKS": getattr(config, "TASKS", []),
    }

    if os.path.exists("config.json"):
        try:
            with open("config.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    base.update(data)
        except Exception as e:
            print("Config read error:", e)

    live_cfg = base
    return live_cfg


def cfg(key, default=None):
    return load_live_config().get(key, default)


def is_admin(user_id):
    owner_str = str(cfg("OWNER_ID", "")).strip()
    admins = [int(x) for x in cfg("ADMIN_IDS", []) if str(x).strip().isdigit()]
    return (owner_str.isdigit() and int(user_id) == int(owner_str)) or (int(user_id) in admins)


def is_bot_live(message):
    if cfg("IS_LIVE", True):
        return True
    if is_admin(message.from_user.id):
        return True
    bot.reply_to(message, cfg("MAINTENANCE_MSG", "البوت تحت الصيانة حالياً."))
    return False


@bot.message_handler(commands=["start"])
def handle_start(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    if uid not in user_balances:
        user_balances[uid] = float(cfg("WELCOME_BONUS", 0) or 0)

    currency = cfg("CURRENCY", "USDT")
    rate = cfg("DAILY_MINING_RATE", 0)
    min_wd = cfg("MIN_WITHDRAWAL", 0)

    bot.send_message(
        message.chat.id,
        f"أهلاً بك في {cfg('BOT_USERNAME', 'البوت')}\n"
        f"رصيدك الحالي: {user_balances[uid]} {currency}\n"
        f"معدل التعدين اليومي: {rate} {currency}\n"
        f"الحد الأدنى للسحب: {min_wd} {currency}\n"
        f"الأوامر: /mine • /balance • /channels"
    )


@bot.message_handler(commands=["mine"])
def handle_mine(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    reward = float(cfg("DAILY_MINING_RATE", 0.02) or 0.02)
    currency = cfg("CURRENCY", "USDT")
    user_balances[uid] = round(user_balances.get(uid, 0.0) + reward, 6)
    bot.reply_to(message, f"+{reward} {currency} | رصيدك: {user_balances[uid]} {currency}")


@bot.message_handler(commands=["balance"])
def handle_balance(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    currency = cfg("CURRENCY", "USDT")
    bot.reply_to(message, f"رصيدك الحالي: {user_balances.get(uid, 0.0)} {currency}")


@bot.message_handler(commands=["channels"])
def handle_channels(message):
    if not is_bot_live(message):
        return
    channels = cfg("CHANNELS", [])
    if not channels:
        bot.reply_to(message, "لا توجد قنوات حالياً.")
        return
    lines = ["قنوات الاشتراك الحالية:"]
    for ch in channels:
        if isinstance(ch, dict):
            lines.append(f"- {ch.get('name', 'قناة')}: {ch.get('url', '')}")
        else:
            lines.append(f"- {ch}")
    bot.reply_to(message, "\n".join(lines))


if __name__ == "__main__":
    load_live_config(force=True)
    print("Bot is running with live config sync...")
    while True:
        try:
            load_live_config()
            bot.infinity_polling(skip_pending=True, timeout=15, long_polling_timeout=15)
        except Exception as e:
            print("Error:", e)
            time.sleep(5)
