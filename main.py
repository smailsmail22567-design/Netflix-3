"""نقطة تشغيل HelM: سيرفر الميني آب + البوت + رابط HTTPS تلقائي.

التشغيل: python3 main.py
المتغيرات في إعدادات السيرفر (Environment) أو ملف .env:
  BOT_TOKEN, OWNER_ID, TURSO_DATABASE_URL, TURSO_AUTH_TOKEN
التوكن والمفاتيح لا تُكتب في أي ملف هنا أبداً.
"""
import json
import os
import platform
import re
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_env_file():
    env_file = BASE_DIR / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file()

import db  # noqa: E402
import server  # noqa: E402

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
WEBAPP_URL_FILE = BASE_DIR / "webapp_url.txt"
FIXED_WEBAPP_URL = os.environ.get("WEBAPP_URL", "").strip()


def current_webapp_url():
    if FIXED_WEBAPP_URL:
        return FIXED_WEBAPP_URL
    try:
        return WEBAPP_URL_FILE.read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def tg_api(method, payload, timeout=35):
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode())


def handle_message(message):
    chat_id = (message.get("chat") or {}).get("id")
    user = message.get("from") or {}
    text = (message.get("text") or "").strip()
    if not chat_id or not text.startswith("/start"):
        return
    # إحالة: /start ref_<id> — تُحسب مرة واحدة للمستخدم الجديد
    parts = text.split(maxsplit=1)
    if len(parts) == 2 and parts[1].startswith("ref_"):
        try:
            referrer_id = int(parts[1][4:])
        except ValueError:
            referrer_id = 0
        if referrer_id and referrer_id != user.get("id"):
            state = db.get_user_state(user["id"])
            if state is None:
                settings = server.get_settings()
                new_state = server.default_user_state()
                new_state["referred_by"] = referrer_id
                db.save_user_state(user["id"], user.get("username", ""), new_state)
                ref_state = {**server.default_user_state(),
                             **(db.get_user_state(referrer_id) or {})}
                ref_state["referrals"] = int(ref_state.get("referrals", 0)) + 1
                reward = float(settings.get("referral_reward", 0.005))
                ref_state["balance"] = round(ref_state["balance"] + reward, 6)
                ref_state["referral_earnings"] = round(
                    ref_state.get("referral_earnings", 0) + reward, 6)
                server._log(ref_state, "مكافأة إحالة", reward)
                db.save_user_state(referrer_id, "", ref_state)
    url = current_webapp_url()
    settings = server.get_settings()
    welcome = settings.get("welcome_message") or (
        f"أهلاً بيك في {settings.get('app_name', 'منصة التعدين والمكافآت')} ⛏️\n"
        "عدّن كل يوم، كمّل المهام، واجمع رصيدك حتى حد السحب.")
    payload = {"chat_id": chat_id, "text": welcome}
    if url:
        payload["reply_markup"] = {"inline_keyboard": [[
            {"text": "⛏️ افتح منصة التعدين", "web_app": {"url": url}}]]}
    else:
        payload["text"] += "\n\nالرابط يجهز في ثواني، عاود ابعث /start."
    tg_api("sendMessage", payload, timeout=15)


def bot_polling():
    offset = 0
    while True:
        try:
            data = tg_api("getUpdates", {"offset": offset, "timeout": 30})
            for update in data.get("result", []):
                offset = max(offset, int(update.get("update_id", 0)) + 1)
                if update.get("message"):
                    try:
                        handle_message(update["message"])
                    except Exception:
                        pass
        except Exception:
            time.sleep(3)


# --- نفق HTTPS تلقائي (نفس طريقة بوت الأعياد المجرّبة على HelM) ---
def ensure_cloudflared():
    path = BASE_DIR / "cloudflared"
    if path.exists() and os.access(path, os.X_OK):
        return path
    arch = platform.machine().lower()
    asset = "cloudflared-linux-arm64" if arch in ("aarch64", "arm64") else "cloudflared-linux-amd64"
    url = f"https://github.com/cloudflare/cloudflared/releases/latest/download/{asset}"
    print(f"Downloading cloudflared ({asset})...", flush=True)
    tmp = BASE_DIR / "cloudflared.tmp"
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(path)
    path.chmod(0o755)
    return path


def _publish_tunnel_url(url):
    if not url.endswith("/"):
        url += "/"
    WEBAPP_URL_FILE.write_text(url, encoding="utf-8")
    print(f"WEBAPP_URL={url}", flush=True)


def _run_cloudflared_once(port):
    pattern = re.compile(r"https://[a-z0-9]+(?:-[a-z0-9]+)+\.trycloudflare\.com")
    binary = ensure_cloudflared()
    proc = subprocess.Popen(
        [str(binary), "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    found = False
    for line in proc.stdout:
        if "failed to request" in line:
            continue
        match = pattern.search(line)
        if match:
            _publish_tunnel_url(match.group(0))
            found = True
    proc.wait()
    return found


def _run_ssh_fallback_once(port):
    pattern = re.compile(r"https://[a-z0-9-]+\.localhost\.run")
    proc = subprocess.Popen(
        ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ServerAliveInterval=30",
         "-R", f"80:127.0.0.1:{port}", "nokey@localhost.run"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    found = False
    for line in proc.stdout:
        match = pattern.search(line)
        if match:
            _publish_tunnel_url(match.group(0))
            found = True
    proc.wait()
    return found


def tunnel_loop(port):
    failures = 0
    while True:
        try:
            found = _run_cloudflared_once(port)
            failures = 0 if found else failures + 1
        except Exception as exc:
            print(f"Tunnel error: {exc}", flush=True)
            failures += 1
        if failures >= 3:
            try:
                _run_ssh_fallback_once(port)
            except Exception as exc:
                print(f"SSH tunnel error: {exc}", flush=True)
            failures = 0
        time.sleep(5)


if __name__ == "__main__":
    port = int(os.environ.get("PORT") or os.environ.get("SERVER_PORT") or 8000)
    print(f".env file found: {(BASE_DIR / '.env').exists()}", flush=True)
    print(f"BOT_TOKEN set: {bool(BOT_TOKEN)}", flush=True)
    print(f"OWNER_ID set: {bool(os.environ.get('OWNER_ID'))}", flush=True)
    print(f"TURSO_AUTH_TOKEN set: {bool(os.environ.get('TURSO_AUTH_TOKEN'))}", flush=True)
    print(f"Storage: {'Turso' if db.using_turso() else 'local file (test only)'}", flush=True)
    if not FIXED_WEBAPP_URL and os.environ.get("DISABLE_TUNNEL") != "1":
        threading.Thread(target=tunnel_loop, args=(port,), daemon=True).start()
    if BOT_TOKEN:
        try:
            me = tg_api("getMe", {}, timeout=15)
            if me.get("ok"):
                print(f"Bot connected: @{me['result'].get('username')}", flush=True)
        except Exception as exc:
            print(f"Bot getMe failed: {exc}", flush=True)
        threading.Thread(target=bot_polling, daemon=True).start()
    server.run(port)
