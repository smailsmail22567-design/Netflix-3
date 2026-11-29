"""سيرفر الميني آب ولوحة التحكم (Flask).
يقدم webapp/index.html على / ولوحة الأدمن webapp/panel.html على /panel.
"""
import json
import os
import random
import threading
import uuid
from datetime import datetime, timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

import config

load_dotenv()

app = Flask(__name__, static_folder="webapp", static_url_path="")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
CONTEST_FILE = os.path.join(BASE_DIR, "contest_state.json")
RUNTIME_CFG_FILE = os.path.join(BASE_DIR, "runtime_config.json")
FILE_LOCK = threading.Lock()

PANEL_PASSWORD = os.getenv("PANEL_PASSWORD", "admin123")


def get_runtime_config() -> dict:
    base = {
        "daily_mining": config.DAILY_MINING,
        "task_reward": config.TASK_REWARD,
        "min_withdrawal": config.MIN_WITHDRAWAL,
        "referral_percent": config.REFERRAL_BONUS_PERCENT,
        "daily_bonus": config.DAILY_BONUS,
        "mining_hours": config.MINING_SESSION_HOURS,
        "wheel_prizes": config.WHEEL_PRIZES,
        "ads_per_spin": config.ADS_PER_SPIN,
        "daily_spin_limit": config.DAILY_SPIN_LIMIT,
    }
    if os.path.exists(RUNTIME_CFG_FILE):
        try:
            with open(RUNTIME_CFG_FILE, encoding="utf-8") as f:
                base.update(json.load(f))
        except Exception:  # noqa: BLE001
            pass
    return base


def save_runtime_config(updates: dict) -> dict:
    cfg = get_runtime_config()
    for k in ("daily_mining", "task_reward", "min_withdrawal", "referral_percent"):
        if k in updates and updates[k] is not None:
            cfg[k] = updates[k]
    with open(RUNTIME_CFG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    return cfg


def is_contest_enabled() -> bool:
    if os.path.exists(CONTEST_FILE):
        try:
            with open(CONTEST_FILE, encoding="utf-8") as f:
                return bool(json.load(f).get("contest_enabled", config.CONTEST_ENABLED))
        except Exception:  # noqa: BLE001
            pass
    return bool(config.CONTEST_ENABLED)


def set_contest_enabled(enabled: bool) -> None:
    with open(CONTEST_FILE, "w", encoding="utf-8") as f:
        json.dump({"contest_enabled": bool(enabled)}, f, ensure_ascii=False, indent=2)


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:  # noqa: BLE001
            pass
    return {"users": {}, "withdrawals": [], "support": [], "total_withdrawn": 0.0}


def save_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_user(data: dict, user_id: str) -> dict:
    users = data.setdefault("users", {})
    user = users.setdefault(user_id, {
        "balance": 0.0,
        "points": 0,
        "mining_until": None,
        "last_daily_bonus": None,
        "tasks_done": [],
        "referrals": 0,
        "referred_by": None,
        "ads_today": 0,
        "ads_progress": 0,
        "spins_today": 0,
        "spins_free": 0,
        "last_spin_day": None,
    })
    today = datetime.utcnow().date().isoformat()
    if user.get("last_spin_day") != today:
        user["last_spin_day"] = today
        user["spins_today"] = 0
        user["ads_today"] = 0
    return user


def check_panel_auth() -> bool:
    sent = request.headers.get("X-Panel-Password", "")
    return bool(PANEL_PASSWORD) and sent == PANEL_PASSWORD


@app.route("/")
def index():
    return send_from_directory("webapp", "index.html")


@app.route("/panel")
def panel():
    return send_from_directory("webapp", "panel.html")


@app.route("/api/config")
def api_config():
    rc = get_runtime_config()
    return jsonify({
        **rc,
        "contest_enabled": is_contest_enabled(),
        "forced_channels": config.FORCED_CHANNELS,
        "tasks": config.DEFAULT_TASKS,
        "support_url": os.getenv("SUPPORT_URL") or config.SUPPORT_URL,
    })


@app.route("/api/state")
def api_state():
    user_id = str(request.args.get("user_id", "demo")).strip() or "demo"
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        save_data(data)
    leaderboard = sorted(
        ((uid, u.get("points", 0)) for uid, u in data["users"].items()),
        key=lambda x: x[1],
        reverse=True,
    )[:10]
    return jsonify({
        "user": user,
        "total_users": len(data["users"]),
        "total_withdrawn": data.get("total_withdrawn", 0.0),
        "leaderboard": [{"user_id": uid, "points": pts} for uid, pts in leaderboard],
        "proofs": [w for w in data.get("withdrawals", []) if w.get("status") == "approved"][-10:],
    })


@app.route("/api/mining/start", methods=["POST"])
def mining_start():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    rc = get_runtime_config()
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        if user.get("mining_until"):
            return jsonify({"ok": False, "error": "التعدين شغال أصلاً"}), 400
        until = datetime.utcnow() + timedelta(hours=rc["mining_hours"])
        user["mining_until"] = until.isoformat() + "Z"
        save_data(data)
    return jsonify({"ok": True, "mining_until": user["mining_until"]})


@app.route("/api/mining/claim", methods=["POST"])
def mining_claim():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    rc = get_runtime_config()
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        if not user.get("mining_until"):
            return jsonify({"ok": False, "error": "ابدأ التعدين أولاً"}), 400
        until = datetime.fromisoformat(user["mining_until"].replace("Z", ""))
        if datetime.utcnow() < until:
            return jsonify({"ok": False, "error": "الجلسة لسه ما خلصتش"}), 400
        speed = 1 + int(user.get("referrals", 0)) * rc["referral_percent"] / 100
        reward = round(rc["daily_mining"] * speed, 6)
        user["balance"] = round(float(user.get("balance", 0.0)) + reward, 6)
        user["mining_until"] = None
        save_data(data)
    return jsonify({"ok": True, "reward": reward, "balance": user["balance"]})


@app.route("/api/daily-bonus", methods=["POST"])
def daily_bonus():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    rc = get_runtime_config()
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        today = datetime.utcnow().date().isoformat()
        if user.get("last_daily_bonus") == today:
            return jsonify({"ok": False, "error": "أخذت مكافأة اليوم أصلاً"}), 400
        user["last_daily_bonus"] = today
        user["balance"] = round(float(user.get("balance", 0.0)) + rc["daily_bonus"], 6)
        save_data(data)
    return jsonify({"ok": True, "reward": rc["daily_bonus"], "balance": user["balance"]})


@app.route("/api/task/complete", methods=["POST"])
def task_complete():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    task_id = body.get("task_id")
    rc = get_runtime_config()
    if not task_id:
        return jsonify({"ok": False, "error": "رقم المهمة غير موجود"}), 400
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        if task_id in user.get("tasks_done", []):
            return jsonify({"ok": False, "error": "المهمة مكتملة أصلاً"}), 400
        user.setdefault("tasks_done", []).append(task_id)
        user["balance"] = round(float(user.get("balance", 0.0)) + rc["task_reward"], 6)
        user["points"] = int(user.get("points", 0)) + 10
        save_data(data)
    return jsonify({"ok": True, "reward": rc["task_reward"], "balance": user["balance"]})


@app.route("/api/ad/watch", methods=["POST"])
def ad_watch():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    rc = get_runtime_config()
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        user["ads_progress"] = int(user.get("ads_progress", 0)) + 1
        user["ads_today"] = int(user.get("ads_today", 0)) + 1
        granted = False
        if user["ads_progress"] >= rc["ads_per_spin"]:
            user["ads_progress"] = 0
            user["spins_free"] = int(user.get("spins_free", 0)) + 1
            granted = True
        save_data(data)
    return jsonify({"ok": True, "granted_spin": granted, "ads_progress": user["ads_progress"]})


@app.route("/api/wheel/spin", methods=["POST"])
def wheel_spin():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    rc = get_runtime_config()
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        if int(user.get("spins_today", 0)) >= rc["daily_spin_limit"]:
            return jsonify({"ok": False, "error": "وصلت لحد اللفات اليومي"}), 400
        if int(user.get("spins_free", 0)) <= 0:
            return jsonify({"ok": False, "error": "ما عندكش لفات، شاهد إعلانات أولاً"}), 400
        user["spins_free"] = int(user["spins_free"]) - 1
        user["spins_today"] = int(user.get("spins_today", 0)) + 1
        prize = random.choice(rc["wheel_prizes"] + [0])
        user["points"] = int(user.get("points", 0)) + prize
        save_data(data)
    return jsonify({"ok": True, "prize": prize, "points": user["points"]})


@app.route("/api/withdraw", methods=["POST"])
def withdraw():
    body = request.get_json(force=True, silent=True) or {}
    user_id = str(body.get("user_id", "demo")).strip() or "demo"
    wallet = str(body.get("wallet", "")).strip()
    rc = get_runtime_config()
    if not wallet:
        return jsonify({"ok": False, "error": "اكتب عنوان محفظتك أولاً"}), 400
    with FILE_LOCK:
        data = load_data()
        user = get_user(data, user_id)
        if float(user.get("balance", 0.0)) < rc["min_withdrawal"]:
            return jsonify({"ok": False, "error": "رصيدك أقل من حد السحب"}), 400
        amount = float(user["balance"])
        user["balance"] = 0.0
        data.setdefault("withdrawals", []).append({
            "id": uuid.uuid4().hex[:8],
            "user_id": user_id,
            "amount": amount,
            "wallet": wallet,
            "status": "pending",
            "date": datetime.utcnow().isoformat() + "Z",
        })
        save_data(data)
    return jsonify({"ok": True, "amount": amount})


# --- مسارات لوحة التحكم ---
@app.route("/api/admin/overview")
def admin_overview():
    if not check_panel_auth():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    with FILE_LOCK:
        data = load_data()
    return jsonify({
        "ok": True,
        "total_users": len(data.get("users", {})),
        "total_withdrawn": data.get("total_withdrawn", 0.0),
        "contest_enabled": is_contest_enabled(),
        "config": get_runtime_config(),
        "withdrawals": data.get("withdrawals", []),
    })


@app.route("/api/admin/contest", methods=["POST"])
def admin_contest():
    if not check_panel_auth():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    body = request.get_json(force=True, silent=True) or {}
    enabled = bool(body.get("enabled", False))
    set_contest_enabled(enabled)
    return jsonify({"ok": True, "contest_enabled": enabled})


@app.route("/api/admin/config", methods=["POST"])
def admin_config():
    if not check_panel_auth():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    body = request.get_json(force=True, silent=True) or {}
    cfg = save_runtime_config(body)
    return jsonify({"ok": True, "config": cfg})


@app.route("/api/admin/withdraw", methods=["POST"])
def admin_withdraw():
    if not check_panel_auth():
        return jsonify({"ok": False, "error": "Unauthorized"}), 401
    body = request.get_json(force=True, silent=True) or {}
    wid = body.get("id")
    action = body.get("action")
    with FILE_LOCK:
        data = load_data()
        for w in data.get("withdrawals", []):
            if w.get("id") == wid and w.get("status") == "pending":
                if action == "approve":
                    w["status"] = "approved"
                    data["total_withdrawn"] = round(float(data.get("total_withdrawn", 0.0)) + float(w["amount"]), 6)
                elif action == "reject":
                    w["status"] = "rejected"
                    u = get_user(data, str(w["user_id"]))
                    u["balance"] = round(float(u.get("balance", 0.0)) + float(w["amount"]), 6)
                break
        save_data(data)
    return jsonify({"ok": True})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
