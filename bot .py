import os
import html
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

BOT_TOKEN = (
    os.getenv("BOT_TOKEN")
    or "8840134332:AAFz1nWw8usvfp6BELrt4WvCdpotZ_Sec4I"
).strip()

OWNER_ID = 7300916931

BOT_CHANNEL_NAME = "📣 قناة البوت"
BOT_CHANNEL_URL = "https://t.me/HEIA43"

PAYOUT_CHANNEL_NAME = "💸 قناة السحب"
PAYOUT_CHANNEL_URL = "https://t.me/prov_ed"

BOT_BUTTON_NAME = "🚀 البوت"
BOT_WEBAPP_URL = "https://smailsmail22567-design.github.io/Netflix-3/"

BOT_SHORT_DESC = (
    "⚡ منصة تعدين ومكافآت ذكية تتيح لك إدارة جلسات التعدين، إتمام المهام، "
    "🎡 تدوير عجلة الحظ، ومتابعة السحوبات بسهولة من مكان واحد 💎."
)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")


def build_start_keyboard() -> InlineKeyboardMarkup:
    markup = InlineKeyboardMarkup()

    btn_payout_channel = InlineKeyboardButton(text=PAYOUT_CHANNEL_NAME, url=PAYOUT_CHANNEL_URL)
    btn_bot_channel = InlineKeyboardButton(text=BOT_CHANNEL_NAME, url=BOT_CHANNEL_URL)
    markup.row(btn_payout_channel, btn_bot_channel)

    btn_bot = InlineKeyboardButton(
        text=BOT_BUTTON_NAME,
        web_app=WebAppInfo(url=BOT_WEBAPP_URL)
    )
    markup.row(btn_bot)

    return markup


@bot.message_handler(commands=["start"])
def handle_start(message: telebot.types.Message):
    user = message.from_user
    raw_name = (
        (user.first_name if user and user.first_name else "")
        or (user.full_name if user and user.full_name else "")
        or "مستخدم"
    ).strip()

    safe_name = html.escape(raw_name)
    safe_desc = html.escape(BOT_SHORT_DESC)

    text = (
        f"👋 أهلا ✨ <b>{safe_name}</b>\n\n"
        f"<blockquote>{safe_desc}</blockquote>"
    )
    bot.send_message(
        chat_id=message.chat.id,
        text=text,
        reply_markup=build_start_keyboard()
    )


if __name__ == "__main__":
    print("Bot started successfully...")
    bot.infinity_polling(skip_pending=True)
