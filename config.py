"""إعدادات بوت التعدين — عدّل الأرقام هنا فقط، ولا تضع توكن هنا أبداً.
التوكن والأيدي يأتيان من متغيرات البيئة (.env)، وليس من هذا الملف.
"""
import os

# --- قيم المشروع الافتراضية (من لوحة التحكم) ---
DAILY_MINING = 0.02          # التعدين اليومي بالدولار
TASK_REWARD = 0.001          # مكافأة كل مهمة نقاط بالدولار
MIN_WITHDRAWAL = 0.05        # حد السحب الأدنى بالدولار
REFERRAL_BONUS_PERCENT = 10  # كل إحالة تزيد سرعة التعدين 10%
DAILY_BONUS = 0.002          # مكافأة الدخول اليومية بالدولار
MINING_SESSION_HOURS = 24    # مدة جلسة التعدين بالساعات

# --- عجلة الحظ والمسابقة ---
WHEEL_PRIZES = [5, 10, 20, 50, 100]  # جوائز العجلة بالنقاط (وحظ أوفر)
ADS_PER_SPIN = 3             # كم إعلان مشاهدة يعطي لفة واحدة
DAILY_SPIN_LIMIT = 5         # عدد اللفات اليومية المسموحة
CONTEST_ENABLED = False      # المسابقة الأسبوعية غير مفعلة افتراضياً

# --- قنوات الاشتراك الإجباري ---
# ضع هنا قنواتك أنت. لا تستخدم روابط غير روابطك.
# كل قناة: اسم يظهر للمستخدم، ورابطها.
FORCED_CHANNELS = [
    {"name": "قناة البوت الرسمية", "url": "https://t.me/your_official_channel"},
    {"name": "قناة إثباتات السحب", "url": "https://t.me/your_proofs_channel"},
    {"name": "مجموعة المناقشة", "url": "https://t.me/your_discussion_group"},
]

# --- مهام النقاط الافتراضية ---
# الاسم هو ما يكتبه المالك في لوحة التحكم، ويظهر بنفس النص للمستخدم.
DEFAULT_TASKS = [
    {"id": "task1", "title": "تابع قناة البوت الرسمية", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "task2", "title": "شارك البوت مع صديق", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "ad1", "title": "شاهد إعلاناً واربح", "reward": TASK_REWARD, "kind": "ad"},
]

# --- متغيرات البيئة (لا تضع قيماً حقيقية هنا) ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = os.getenv("ADMIN_ID", "")  # رقم حساب الأدمن في تيليجرام
WEBAPP_URL = os.getenv("WEBAPP_URL", "")  # رابط الميني آب https://...

# رابط الدعم (ضع يوزر الدعم الخاص بك، مثال: https://t.me/your_support)
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/your_support")
