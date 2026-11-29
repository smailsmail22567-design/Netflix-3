"""بوت التعدين في تيليجرام.
التشغيل: python3 bot.py
التوكن والأيدي من متغيرات البيئة فقط (.env) — لا تضع توكن حقيقي في الكود أبداً.
"""
import logging
import os

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

import config

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "") or config.BOT_TOKEN
ADMIN_ID = os.getenv("ADMIN_ID", "") or config.ADMIN_ID
WEBAPP_URL = os.getenv("WEBAPP_URL", "") or config.WEBAPP_URL

if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN غير مضبوط. ضعه في ملف .env (انسخ .env.example أولاً).")


def is_admin(user_id: int) -> bool:
    return str(user_id) == str(ADMIN_ID) and ADMIN_ID != ""


async def check_subscribed(bot, user_id: int) -> list:
    """ترجع قائمة القنوات التي لم يشترك فيها المستخدم بعد."""
    missing = []
    for ch in config.FORCED_CHANNELS:
        url = ch["url"].rstrip("/")
        username = url.split("/")[-1]
        if not username or username.startswith("your_"):
            continue  # قناة لم يضبطها المالك بعد، نتخطاها
        try:
            member = await bot.get_chat_member(chat_id="@" + username, user_id=user_id)
            if member.status in ("left", "kicked"):
                missing.append(ch)
        except Exception as exc:  # noqa: BLE001 - القناة قد تكون خاصة أو غير موجودة
            logger.warning("لا أستطيع التحقق من %s: %s", username, exc)
            missing.append(ch)
    return missing


def gate_keyboard(missing: list) -> InlineKeyboardMarkup:
    rows = []
    for ch in missing:
        rows.append([InlineKeyboardButton(f"اشترك في {ch['name']}", url=ch["url"])])
    rows.append([InlineKeyboardButton("✅ تحققت من الاشتراك", callback_data="check_sub")])
    return InlineKeyboardMarkup(rows)


def app_keyboard() -> InlineKeyboardMarkup:
    if not WEBAPP_URL:
        return InlineKeyboardMarkup([])
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("⛏️ افتح تطبيق التعدين", web_app=WebAppInfo(url=WEBAPP_URL))]]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    missing = await check_subscribed(context.bot, user.id)
    if missing:
        text = (
            "👋 أهلاً بك في بوت التعدين!\n\n"
            "قبل الدخول، لازم تشترك في قنوات البوت الرسمية "
            "(قنوات البوت ومصداقيته):\n"
            + "\n".join(f"• {ch['name']}" for ch in missing)
            + "\n\nاشترك فيهم كلهم، وبعدها اضغط «تحققت من الاشتراك»."
        )
        await update.message.reply_text(text, reply_markup=gate_keyboard(missing))
        return
    await update.message.reply_text(
        f"👋 أهلاً بك يا {user.first_name}!\n\n"
        f"💰 التعدين اليومي: ${config.DAILY_MINING}\n"
        f"🎯 كل مهمة: ${config.TASK_REWARD}\n"
        f"💸 حد السحب: ${config.MIN_WITHDRAWAL}\n"
        f"👥 كل إحالة: +{config.REFERRAL_BONUS_PERCENT}% سرعة\n\n"
        "اضغط الزر بالأسفل لفتح التطبيق.",
        reply_markup=app_keyboard(),
    )


async def check_sub(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    missing = await check_subscribed(context.bot, query.from_user.id)
    if missing:
        names = ", ".join(ch["name"] for ch in missing)
        await query.edit_message_text(
            f"❌ لسه ما اشتركتش في: {names}\nاشترك فيهم كلهم وبعدها اضغط تحقق مرة تانية.",
            reply_markup=gate_keyboard(missing),
        )
        return
    await query.edit_message_text(
        "✅ تم التحقق، أهلاً بك! اضغط الزر لفتح التطبيق.",
        reply_markup=app_keyboard(),
    )


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ هذا الأمر للأدمن فقط.")
        return
    text = (
        "🛠 لوحة الأدمن (أوامر البوت):\n\n"
        "/stats — إحصائيات عامة\n"
        "/contest_on — تفعيل المسابقة الأسبوعية\n"
        "/contest_off — إيقاف المسابقة الأسبوعية\n\n"
        "باقي الإعدادات (التعدين، المهام، السحب، الإعلانات) "
        "تُضبط من ملف config.py أو من لوحة التحكم."
    )
    await update.message.reply_text(text)


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ هذا الأمر للأدمن فقط.")
        return
    await update.message.reply_text(
        "📊 إحصائيات عامة:\n"
        f"• التعدين اليومي: ${config.DAILY_MINING}\n"
        f"• مكافأة المهمة: ${config.TASK_REWARD}\n"
        f"• حد السحب: ${config.MIN_WITHDRAWAL}\n"
        f"• المسابقة: {'مفعلة ✅' if config.CONTEST_ENABLED else 'غير مفعلة ❌'}\n"
        f"• إعلانات لكل لفة: {config.ADS_PER_SPIN}\n"
        f"• لفات اليوم: {config.DAILY_SPIN_LIMIT}\n\n"
        "(أرقام المستخدمين والسحب الكاملة موجودة في قاعدة بيانات السيرفر.)"
    )


async def contest_on(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    config.CONTEST_ENABLED = True
    await update.message.reply_text("✅ تم تفعيل المسابقة الأسبوعية، وظهر زرها في التطبيق.")


async def contest_off(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    config.CONTEST_ENABLED = False
    await update.message.reply_text("⏸ تم إيقاف المسابقة الأسبوعية، واختفى زرها من التطبيق.")


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("contest_on", contest_on))
    app.add_handler(CommandHandler("contest_off", contest_off))
    app.add_handler(CallbackQueryHandler(check_sub, pattern="^check_sub$"))
    logger.info("البوت يعمل... اضغط Ctrl+C للإيقاف.")
    app.run_polling()


if __name__ == "__main__":
    main()
