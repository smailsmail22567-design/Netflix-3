import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = "7300916931"
BOT_USERNAME = "Tadin"
CURRENCY = "USDT"
IS_LIVE = True
MAINTENANCE_MSG = "البوت تحت الصيانة حالياً، سنعود قريباً."
DAILY_MINING_RATE = 0.02
MIN_WITHDRAWAL = 0.05
MAX_DAILY_WITHDRAWAL = 5
TASK_REWARD = 0.001
REFERRAL_PERCENT = 10
MAX_REFERRALS = 100
WELCOME_BONUS = 0.005
DAILY_BONUS_ENABLED = True
DAILY_BONUS_AMOUNT = 0.002
MINING_HOURS = 24
CONTEST_ENABLED = True
ADS_PER_SPIN = 1
DAILY_SPIN_LIMIT = 5
WHEEL_SLOTS = ["0.002", "0.005", "حظ أوفر"]
ADS_ENABLED = True
ADS_LIST = [
    {
        "id": 1,
        "title": "إعلان راعي البوت",
        "url": "https://t.me/MiningBotChannel",
        "reward": "0.001",
        "active": True,
    }
]
CUSTOM_BUTTONS = []
FAQ = []
ADMIN_IDS = []
CHANNELS = ["https://t.me/MiningBotChannel"]
TASKS = [
    {
        "id": 1,
        "title": "اشتراك القناة الرسمية",
        "reward": "0.001",
        "url": "https://t.me/MiningBotChannel",
        "active": True,
    }
]
