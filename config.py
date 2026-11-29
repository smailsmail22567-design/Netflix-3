"""إعدادات بوت التعدين — مولّدة من لوحة التحكم. عدّل من اللوحة ثم نزّل الملف من جديد."""
import os

# --- قيم من لوحة التحكم ---
BOT_USERNAME = ""
BOT_ENABLED = True  # مفتاح تشغيل/إيقاف البوت من اللوحة
DAILY_MINING = 0.02          # التعدين اليومي بالدولار
TASK_REWARD = 0.001          # مكافأة كل مهمة نقاط بالدولار
MIN_WITHDRAWAL = 0.05        # حد السحب الأدنى بالدولار
REFERRAL_BONUS_PERCENT = 10  # كل إحالة تزيد سرعة التعدين بهذه النسبة
MINING_ENABLED = True      # التعدين مفعّل من اللوحة
DAILY_BONUS = 0          # مكافأة الدخول اليومية بالدولار (0 = متوقفة)
MINING_SESSION_HOURS = 24    # مدة جلسة التعدين بالساعات

# --- عجلة الحظ والمسابقة ---
WHEEL_PRIZES = [5, 10, 20, 50, 100, 0]  # جوائز العجلة بالنقاط
ADS_PER_SPIN = 3             # كم إعلان مشاهدة يعطي لفة واحدة
DAILY_SPIN_LIMIT = 5         # عدد اللفات اليومية المسموحة
CONTEST_ENABLED = False      # المسابقة الأسبوعية

# --- قنوات الاشتراك الإجباري (المفعّلة في اللوحة) ---
FORCED_CHANNELS = [
]

# --- مهام النقاط (المفعّلة في اللوحة، بالاسم الذي كتبه المالك) ---
DEFAULT_TASKS = [
]

# --- الأدمن المضافون من اللوحة ---
ADMIN_IDS = []

# --- متغيرات البيئة (التوكن لا يوضع في هذا الملف أبداً) ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "8840134332:AAFz1nWw8usvfp6BELrt4WvCdpotZ_Sec4I")
ADMIN_ID = os.getenv("ADMIN_ID", "7300916931")  # رقم حساب الأدمن في تيليجرام
WEBAPP_URL = os.getenv("WEBAPP_URL", "")  # رابط الميني آب https://...

# رابط الدعم
SUPPORT_URL = os.getenv("SUPPORT_URL", "")
