"""سيرفر الميني آب: يقدّم الواجهة ويحفظ كل شيء في Turso.

- يتحقق من توقيع Telegram initData في السيرفر (التوكن لا يصل للمتصفح).
- حالة كل مستخدم (رصيد، تعدين، مهام، عجلة، إحالات) في جدول users.
- إعدادات لوحة التحكم (الأقسام الـ15) في جدول settings، وتُطبَّق على
  البوت مباشرة لأن الواجهة تقرأها من السيرفر.
- الأسرار من متغيرات البيئة فقط: BOT_TOKEN, OWNER_ID,
  TURSO_DATABASE_URL, TURSO_AUTH_TOKEN.
"""
import hashlib
import hmac
import json
import os
import random
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl

import db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
OWNER_ID = os.environ.get("OWNER_ID", "").strip()

DEFAULT_SETTINGS = {
    "bot_live": True,
    "app_name": "منصة التعدين والمكافآت",
    "bot_username": "Hfh_u_bot",
    "app_description": "",
    "welcome_message": "",
    "app_color": "#5da88a",
    "daily_mining": 0.02,
    "min_withdrawal": 0.05,
    "task_reward": 0.001,
    "referral_reward": 0.005,
    "referral_speed_percent": 10,
    "daily_bonus": 0.002,
    "mining_session_hours": 24,
    "ad_task_reward": 0.002,
    "ad_task_count": 3,
    "ads_per_spin": 3,
    "daily_spin_limit": 5,
    "points_value_100": 0.01,
    "competition_enabled": False,
    "competition_name": "المسابقة الأسبوعية",
    "competition_description": "",
    "competition_prize": "",
    "free_spins_per_ad": 1,
    "daily_ad_limit": 20,
    "reminder_enabled": True,
    "reminder_text": "جلستك خلصت وأرباحها جاهزة — استلمها وابدأ التعدين من جديد.",
    "proofs_channel_name": "",
    "proofs_channel_url": "",
    "support_url": "",
    "sections": {"mining": True, "daily": True, "tasks": True, "wheel": True, "withdraw": True},
    "tasks": [
        {"id": "task1", "title": "اشترك في قناة البوت", "description": "",
         "link": "https://t.me/HEIA43", "reward": 0.001, "kind": "normal", "hidden": False},
        {"id": "task2", "title": "اشترك في قناة الإثباتات", "description": "",
         "link": "https://t.me/prov_ed", "reward": 0.001, "kind": "normal", "hidden": False},
        {"id": "task3", "title": "اشترك في قناة التحديثات", "description": "",
         "link": "https://t.me/telegram", "reward": 0.001, "kind": "normal", "hidden": False},
    ],
    "wheel_segments": [
        {"name": "5 نقطة", "points": 5, "chance": 30, "color": "#7ba98f", "enabled": True},
        {"name": "10 نقطة", "points": 10, "chance": 25, "color": "#7d9bb5", "enabled": True},
        {"name": "20 نقطة", "points": 20, "chance": 20, "color": "#c2a878", "enabled": True},
        {"name": "50 نقطة", "points": 50, "chance": 12, "color": "#9a8ab0", "enabled": True},
        {"name": "100 نقطة", "points": 100, "chance": 5, "color": "#7fa8a3", "enabled": True},
        {"name": "حظ أوفر", "points": 0, "chance": 8, "color": "#b58a7d", "enabled": True},
    ],
    "forced_channels": [],
    "admins": [],
    "faq": [],
    "custom_buttons": [],
    "broadcast": None,
    "broadcast_log": [],
    "extra_participants": [],
}


def get_settings():
    saved = db.get_setting("panel_settings", None)
    settings = dict(DEFAULT_SETTINGS)
    if isinstance(saved, dict):
        settings.update(saved)
    return settings


def default_user_state():
    return {
        "balance": 0.0, "total_earned": 0.0, "operations": [],
        "mining_started_at": None, "last_daily_at": None,
        "tasks_done": {}, "ads_today": 0, "ads_day": "",
        "ad_task_progress": 0, "ad_task_done_day": "",
        "spins_today": 0, "spins_day": "", "wheel_points": 0,
        "competition_points": 0, "referrals": 0, "referral_earnings": 0.0,
        "referred_by": None, "banned": False, "channels_opened": [],
    }


def _today():
    return time.strftime("%Y-%m-%d", time.gmtime())


def _roll_day(state):
    today = _today()
    if state.get("ads_day") != today:
        state["ads_day"] = today
        state["ads_today"] = 0
        state["ad_task_progress"] = 0
    if state.get("spins_day") != today:
        state["spins_day"] = today
        state["spins_today"] = 0
    return state


def _log(state, label, amount):
    state.setdefault("operations", []).insert(
        0, {"label": label, "amount": round(amount, 6), "at": int(time.time())})
    state["operations"] = state["operations"][:50]
    if amount > 0:
        state["total_earned"] = round(state.get("total_earned", 0) + amount, 6)


# --- التحقق من Telegram initData ---
def verify_init_data(init_data):
    """يرجع بيانات المستخدم إذا التوقيع صحيح، وإلا None."""
    if not init_data or not BOT_TOKEN:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    got_hash = pairs.pop("hash", "")
    if not got_hash:
        return None
    auth_date = int(pairs.get("auth_date", "0") or 0)
    if auth_date and abs(time.time() - auth_date) > 86400:
        return None  # توقيع قديم
    check = "\n".join(f"{k}={pairs[k]}" for k in sorted(pairs))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    calc = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, got_hash):
        return None
    try:
        return json.loads(pairs.get("user", "{}"))
    except Exception:
        return None


def is_admin(user_id, settings):
    if OWNER_ID and str(user_id) == str(OWNER_ID):
        return True
    return any(str(a.get("id")) == str(user_id) for a in settings.get("admins", []))


def public_state(user, settings):
    state = db.get_user_state(user["id"]) or default_user_state()
    state = _roll_day({**default_user_state(), **state})
    db.save_user_state(user["id"], user.get("username", ""), state)
    return {
        "user": {"id": user["id"], "username": user.get("username", ""),
                 "first_name": user.get("first_name", "")},
        "is_admin": is_admin(user["id"], settings),
        "settings": settings,
        "state": state,
        "server_time": int(time.time()),
        "storage": "turso" if db.using_turso() else "local",
    }


def handle_action(user, settings, action, payload):
    """ينفّذ عملية مستخدم في السيرفر ويرجع (state, message, extra)."""
    state = _roll_day({**default_user_state(),
                       **(db.get_user_state(user["id"]) or {})})
    if state.get("banned"):
        return state, "حسابك محظور من استخدام البوت.", {}
    if not settings.get("bot_live", True) and not is_admin(user["id"], settings):
        return state, "البوت متوقف مؤقتاً.", {}
    now = int(time.time())
    msg, extra = "", {}

    if action == "mining_start":
        if state.get("mining_started_at"):
            msg = "جلسة التعدين خدامة أصلاً."
        else:
            state["mining_started_at"] = now
            msg = "بدأت جلسة التعدين ⛏️"
    elif action == "mining_claim":
        started = state.get("mining_started_at")
        hours = float(settings.get("mining_session_hours", 24))
        if not started:
            msg = "ما كاين حتى جلسة خدامة."
        elif now - started < hours * 3600:
            msg = "الجلسة ما كملتش بعد."
        else:
            speed = 1 + state.get("referrals", 0) * float(
                settings.get("referral_speed_percent", 10)) / 100.0
            amount = round(float(settings.get("daily_mining", 0.02)) * speed, 6)
            state["balance"] = round(state["balance"] + amount, 6)
            state["mining_started_at"] = None
            _log(state, "أرباح التعدين", amount)
            msg = f"استلمت ${amount:.4f} ✅"
    elif action == "daily_bonus":
        if state.get("last_daily_at") and now - state["last_daily_at"] < 86400:
            msg = "استلمت مكافأة اليوم أصلاً، ارجع غدوة."
        else:
            amount = float(settings.get("daily_bonus", 0.002))
            state["balance"] = round(state["balance"] + amount, 6)
            state["last_daily_at"] = now
            _log(state, "المكافأة اليومية", amount)
            msg = f"استلمت ${amount:.4f} 🎁"
    elif action == "task_complete":
        task_id = str(payload.get("task_id", ""))
        task = next((t for t in settings.get("tasks", []) if t.get("id") == task_id), None)
        if not task or task.get("hidden"):
            msg = "المهمة غير موجودة."
        elif state["tasks_done"].get(task_id) == _today():
            msg = "كملت هذي المهمة اليوم."
        else:
            amount = float(task.get("reward", settings.get("task_reward", 0.001)))
            state["balance"] = round(state["balance"] + amount, 6)
            state["tasks_done"][task_id] = _today()
            _log(state, f"مهمة: {task.get('title', '')}", amount)
            msg = f"استلمت ${amount:.4f} ✅"
    elif action == "ad_watch":
        if state["ads_today"] >= int(settings.get("daily_ad_limit", 20)):
            msg = "وصلت لحد الإعلانات اليومي."
        else:
            state["ads_today"] += 1
            if state.get("ad_task_done_day") != _today():
                state["ad_task_progress"] += 1
                if state["ad_task_progress"] >= int(settings.get("ad_task_count", 3)):
                    amount = float(settings.get("ad_task_reward", 0.002))
                    state["balance"] = round(state["balance"] + amount, 6)
                    state["ad_task_done_day"] = _today()
                    state["ad_task_progress"] = 0
                    _log(state, "مهمة مشاهدة الإعلانات", amount)
                    msg = f"كملت مهمة الإعلانات واستلمت ${amount:.4f} ✅"
            if not msg:
                msg = "تشاف الإعلان (+1) 📺"
    elif action == "wheel_spin":
        need = int(settings.get("ads_per_spin", 3))
        if state["spins_today"] >= int(settings.get("daily_spin_limit", 5)):
            msg = "وصلت لحد اللفات اليومي."
        elif state["ads_today"] < need * (state["spins_today"] + 1):
            msg = f"شاهد {need} إعلانات باش تلف العجلة."
        else:
            segments = [s for s in settings.get("wheel_segments", []) if s.get("enabled", True)]
            total = sum(max(0, int(s.get("chance", 0))) for s in segments) or 1
            pick, acc, chosen = random.randint(1, total), 0, segments[-1] if segments else {"points": 0, "name": "حظ أوفر"}
            for seg in segments:
                acc += max(0, int(seg.get("chance", 0)))
                if pick <= acc:
                    chosen = seg
                    break
            points = int(chosen.get("points", 0))
            state["spins_today"] += 1
            state["wheel_points"] += points
            state["competition_points"] += points
            extra = {"segment": chosen}
            msg = f"ربحت {points} نقطة 🎡" if points else "حظ أوفر، جرّب مرة أخرى."
    elif action == "convert_points":
        points = int(state.get("wheel_points", 0))
        if points < 100:
            msg = "لازم 100 نقطة على الأقل للتحويل."
        else:
            amount = round(points / 100.0 * float(settings.get("points_value_100", 0.01)), 6)
            state["wheel_points"] = 0
            state["balance"] = round(state["balance"] + amount, 6)
            _log(state, "تحويل نقاط العجلة", amount)
            msg = f"حوّلت {points} نقطة إلى ${amount:.4f} ✅"
    elif action == "withdraw":
        amount = float(payload.get("amount") or 0)
        address = str(payload.get("address", "")).strip()
        min_w = float(settings.get("min_withdrawal", 0.05))
        gram_ok = bool(re.fullmatch(r"[EU]Q[A-Za-z0-9_-]{46}", address))
        binance_ok = bool(re.fullmatch(r"\d{6,12}", address))
        if amount < min_w:
            msg = f"حد السحب الأدنى ${min_w:.2f}."
        elif amount > state["balance"]:
            msg = "رصيدك ما يكفيش."
        elif not (gram_ok or binance_ok):
            msg = "العنوان غير صحيح: حط عنوان GRAM (يبدأ بـ UQ/EQ) أو Binance ID رقمي."
        else:
            state["balance"] = round(state["balance"] - amount, 6)
            wid = db.add_withdrawal(user["id"], amount, address)
            _log(state, "طلب سحب", -amount)
            extra = {"withdrawal_id": wid}
            msg = "تبعث طلب السحب ✅ يتخصم من رصيدك حتى يتوافق عليه."
    elif action == "support":
        message = str(payload.get("message", "")).strip()[:1000]
        if not message:
            msg = "اكتب سؤالك أولاً."
        else:
            db.add_ticket(user["id"], message)
            msg = "وصل سؤالك للدعم ✅"
    elif action == "channel_opened":
        url = str(payload.get("url", ""))
        if url and url not in state["channels_opened"]:
            state["channels_opened"].append(url)
        msg = ""
    else:
        msg = "عملية غير معروفة."

    db.save_user_state(user["id"], user.get("username", ""), state)
    return state, msg, extra


def panel_data(settings):
    users = db.list_users()
    withdrawals = db.list_withdrawals()
    tickets = db.list_tickets()
    leaderboard = [
        {"name": u["username"] or str(u["user_id"]), "user_id": u["user_id"],
         "points": int(u["state"].get("competition_points", 0))}
        for u in users if int(u["state"].get("competition_points", 0)) > 0
    ] + list(settings.get("extra_participants", []))
    leaderboard.sort(key=lambda x: -int(x.get("points", 0)))
    return {
        "settings": settings,
        "users": [{"user_id": u["user_id"], "username": u["username"],
                   "balance": u["state"].get("balance", 0),
                   "referrals": u["state"].get("referrals", 0),
                   "banned": bool(u["state"].get("banned")),
                   "wheel_points": u["state"].get("wheel_points", 0)} for u in users],
        "withdrawals": withdrawals,
        "tickets": tickets,
        "leaderboard": leaderboard,
        "stats": {
            "users": len(users),
            "total_balances": round(sum(u["state"].get("balance", 0) for u in users), 6),
            "pending_withdrawals": sum(1 for w in withdrawals if w["status"] == "pending"),
            "approved_withdrawals": round(
                sum(w["amount"] for w in withdrawals if w["status"] == "approved"), 6),
            "banned": sum(1 for u in users if u["state"].get("banned")),
            "storage": "turso" if db.using_turso() else "local",
        },
    }


def panel_action(settings, action, payload):
    """عمليات الأدمن من اللوحة. ترجع رسالة."""
    if action == "save_settings":
        new = payload.get("settings") or {}
        merged = dict(settings)
        for key, value in new.items():
            if key in DEFAULT_SETTINGS:
                merged[key] = value
        db.save_setting("panel_settings", merged)
        return "تحفظ الضبط وتطبّق على البوت مباشرة ✅"
    if action == "reset_settings":
        db.save_setting("panel_settings", dict(DEFAULT_SETTINGS))
        return "رجعنا للقيم الأصلية."
    if action in ("withdraw_approve", "withdraw_reject", "withdraw_delete"):
        w = db.get_withdrawal(payload.get("id"))
        if not w:
            return "الطلب غير موجود."
        if action == "withdraw_approve":
            db.set_withdrawal_status(w["id"], "approved")
            return "توافق على طلب السحب ✅"
        # الرفض/الحذف لطلب معلّق يرجّع المبلغ مرة واحدة فقط
        if w["status"] == "pending":
            state = {**default_user_state(), **(db.get_user_state(w["user_id"]) or {})}
            state["balance"] = round(state["balance"] + w["amount"], 6)
            _log(state, "استرجاع طلب سحب", w["amount"])
            db.save_user_state(w["user_id"], "", state)
        if action == "withdraw_delete":
            db.delete_withdrawal(w["id"])
            return "تحذف الطلب ورجع المبلغ لصاحبه."
        db.set_withdrawal_status(w["id"], "rejected")
        return "ترفض الطلب ورجع المبلغ لصاحبه."
    if action == "credit_user":
        uid = int(payload.get("user_id") or 0)
        amount = float(payload.get("amount") or 0)
        if not uid or amount == 0:
            return "حط رقم المستخدم والمبلغ."
        state = {**default_user_state(), **(db.get_user_state(uid) or {})}
        state["balance"] = round(state["balance"] + amount, 6)
        _log(state, "إضافة رصيد من اللوحة", amount)
        db.save_user_state(uid, "", state)
        return "تزاد الرصيد ✅"
    if action == "ban_user":
        uid = int(payload.get("user_id") or 0)
        state = {**default_user_state(), **(db.get_user_state(uid) or {})}
        state["banned"] = not bool(state.get("banned"))
        db.save_user_state(uid, "", state)
        return "تحظر المستخدم." if state["banned"] else "تفك الحظر."
    if action == "ticket_close":
        db.set_ticket_status(payload.get("id"), "closed")
        return "تسكرت التذكرة."
    if action == "new_week":
        for u in db.list_users():
            state = u["state"]
            state["competition_points"] = 0
            db.save_user_state(u["user_id"], u["username"], state)
        settings["extra_participants"] = []
        db.save_setting("panel_settings", settings)
        return "بدات مسابقة أسبوع جديد، تصفّرت النقاط."
    return "عملية غير معروفة."


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _user(self):
        return verify_init_data(self.headers.get("X-Telegram-Init-Data", ""))

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            path = os.path.join(BASE_DIR, "index.html")
            with open(path, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/health":
            self._send_json({"ok": True, "storage": "turso" if db.using_turso() else "local"})
        elif self.path == "/api/state":
            user = self._user()
            if not user:
                return self._send_json({"error": "unauthorized"}, 401)
            self._send_json(public_state(user, get_settings()))
        elif self.path == "/api/panel":
            user, settings = self._user(), get_settings()
            if not user or not is_admin(user["id"], settings):
                return self._send_json({"error": "forbidden"}, 403)
            self._send_json(panel_data(settings))
        else:
            self._send_json({"error": "not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            payload = {}
        user, settings = self._user(), get_settings()
        if self.path == "/api/action":
            if not user:
                return self._send_json({"error": "unauthorized"}, 401)
            state, msg, extra = handle_action(
                user, settings, str(payload.get("action", "")), payload)
            self._send_json({"state": state, "message": msg, "extra": extra,
                             "settings": settings})
        elif self.path == "/api/panel/action":
            if not user or not is_admin(user["id"], settings):
                return self._send_json({"error": "forbidden"}, 403)
            msg = panel_action(settings, str(payload.get("action", "")), payload)
            data = panel_data(get_settings())
            data["message"] = msg
            self._send_json(data)
        else:
            self._send_json({"error": "not found"}, 404)


def run(port):
    db.using_turso()  # إنشاء الجداول عند بدء التشغيل
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
