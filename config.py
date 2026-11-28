"""إعدادات بوت التعدين."""
import os

# --- قيم المشروع الافتراضية ---
DAILY_MINING = 0.02
TASK_REWARD = 0.001
MIN_WITHDRAWAL = 0.05
REFERRAL_BONUS_PERCENT = 10
DAILY_BONUS = 0.002
MINING_SESSION_HOURS = 24

# --- عجلة الحظ والمسابقة ---
WHEEL_PRIZES = [5, 10, 20, 50, 100]
ADS_PER_SPIN = 3
DAILY_SPIN_LIMIT = 5
CONTEST_ENABLED = False

# --- قنوات الاشتراك الإجباري ---
FORCED_CHANNELS = [
    {"name": "قناة البوت الرسمية", "url": "https://t.me/your_official_channel"},
    {"name": "قناة إثباتات السحب", "url": "https://t.me/your_proofs_channel"},
    {"name": "مجموعة المناقشة", "url": "https://t.me/your_discussion_group"},
]

# --- مهام النقاط الافتراضية ---
DEFAULT_TASKS = [
    {"id": "task1", "title": "تابع قناة البوت الرسمية", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "task2", "title": "شارك البوت مع صديق", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "ad1", "title": "شاهد إعلاناً واربح", "reward": TASK_REWARD, "kind": "ad"},
]

# --- بيانات البوت والأدمن والروابط ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "8840134332:AAFz1nWw8usvfp6BELrt4WvCdpotZ_Sec4I")
ADMIN_ID = os.getenv("ADMIN_ID", "7300916931")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://smailsmail22567-design.github.io/Netflix-3/")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/your_support")
