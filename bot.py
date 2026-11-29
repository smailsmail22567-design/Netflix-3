import os
import time
import telebot
import config

token = (os.getenv("BOT_TOKEN") or getattr(config, "BOT_TOKEN", "")).strip()
if not token:
    raise RuntimeError("يرجى إضافة BOT_TOKEN في GitHub Secrets أو داخل config.py.")

bot = telebot.TeleBot(token)
user_balances = {}


def is_admin(user_id):
    owner_str = str(getattr(config, "OWNER_ID", "")).strip()
    admins = [
        int(x)
        for x in getattr(config, "ADMIN_IDS", [])
        if str(x).strip().isdigit()
    ]
    return (owner_str.isdigit() and int(user_id) == int(owner_str)) or (
        int(user_id) in admins
    )


def is_bot_live(message):
    if getattr(config, "IS_LIVE", True):
        return True
    if is_admin(message.from_user.id):
        return True
    bot.reply_to(
        message,
        getattr(config, "MAINTENANCE_MSG", "البوت تحت الصيانة حالياً."),
    )
    return False


@bot.message_handler(commands=["start"])
def handle_start(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    if uid not in user_balances:
        user_balances[uid] = float(getattr(config, "WELCOME_BONUS", 0) or 0)

    currency = getattr(config, "CURRENCY", "USDT")
    rate = getattr(config, "DAILY_MINING_RATE", 0)
    min_wd = getattr(config, "MIN_WITHDRAWAL", 0)

    text = (
        f"أهلاً بك في {getattr(config, 'BOT_USERNAME', 'البوت')}\n"
        f"رصيدك الحالي: {user_balances[uid]} {currency}\n"
        f"معدل التعدين اليومي: {rate} {currency}\n"
        f"الحد الأدنى للسحب: {min_wd} {currency}\n\n"
        f"الأوامر: /mine للتعدين • /balance للرصيد • /tasks للمهام"
    )
    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["mine"])
def handle_mine(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    reward = float(getattr(config, "DAILY_MINING_RATE", 0.02) or 0.02)
    currency = getattr(config, "CURRENCY", "USDT")
    user_balances[uid] = round(user_balances.get(uid, 0.0) + reward, 6)
    bot.reply_to(
        message,
        f"تمت إضافة +{reward} {currency} إلى رصيدك. رصيدك الآن: {user_balances[uid]} {currency}",
    )


@bot.message_handler(commands=["balance"])
def handle_balance(message):
    if not is_bot_live(message):
        return
    uid = message.from_user.id
    currency = getattr(config, "CURRENCY", "USDT")
    bot.reply_to(
        message,
        f"رصيدك الحالي: {user_balances.get(uid, 0.0)} {currency}",
    )


@bot.message_handler(commands=["tasks"])
def handle_tasks(message):
    if not is_bot_live(message):
        return
    tasks = getattr(config, "TASKS", [])
    currency = getattr(config, "CURRENCY", "USDT")
    if not tasks:
        bot.reply_to(message, "لا توجد مهام متاحة حالياً.")
        return

    lines = ["المهام المتاحة:"]
    for t in tasks:
        if t.get("active", True):
            lines.append(
                f"- {t.get('title', 'مهمة')} | المكافأة: {t.get('reward', 0)} {currency} | {t.get('url', '')}"
            )
    bot.reply_to(message, "\n".join(lines))


if __name__ == "__main__":
    print("Bot is running...")
    while True:
        try:
            bot.infinity_polling(
                skip_pending=True, timeout=20, long_polling_timeout=20
            )
        except Exception as e:
            print("Error:", e)
            time.sleep(5)
