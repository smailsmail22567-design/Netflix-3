# بوت التعدين + سيرفر الميني آب — كل شيء في ملف واحد.
# التشغيل:
#   pip install python-telegram-bot Flask
#   python3 mining_bot.py
# التوكن والأيدي ورابط الميني آب مكتوبين هنا في أول الملف.
# ملاحظة: الملف ده فيه التوكن، فما ترفعهوش على ريبو عام وما تبعتهوش لحد.

BOT_TOKEN = "8840134332:AAFz1nWw8usvfp6BELrt4WvCdpotZ_Sec4I"
ADMIN_ID = "7300916931"
WEBAPP_URL = "https://mini-app-eqrd.netlify.app"

# --- إعدادات المشروع ---
DAILY_MINING = 0.02
TASK_REWARD = 0.001
MIN_WITHDRAWAL = 0.05
REFERRAL_BONUS_PERCENT = 10
DAILY_BONUS = 0.002
MINING_SESSION_HOURS = 24
WHEEL_PRIZES = [5, 10, 20, 50, 100]
ADS_PER_SPIN = 3
DAILY_SPIN_LIMIT = 5
CONTEST_ENABLED = False

FORCED_CHANNELS = [
    {"name": "قناة البوت الرسمية", "url": "https://t.me/your_official_channel"},
    {"name": "قناة إثباتات السحب", "url": "https://t.me/your_proofs_channel"},
    {"name": "مجموعة المناقشة", "url": "https://t.me/your_discussion_group"},
]

DEFAULT_TASKS = [
    {"id": "task1", "title": "تابع قناة البوت الرسمية", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "task2", "title": "شارك البوت مع صديق", "reward": TASK_REWARD, "kind": "normal"},
    {"id": "ad1", "title": "شاهد إعلاناً واربح", "reward": TASK_REWARD, "kind": "ad"},
]

SUPPORT_URL = "https://t.me/your_support"

# --- صفحة الميني آب ---
WEBAPP_HTML = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>بوت التعدين</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
:root{--bg:#0f1420;--card:#1a2138;--gold:#f5b301;--green:#22c55e;--blue:#2a9df4;--text:#fff;--muted:#9aa4b2}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"Segoe UI",Tahoma,sans-serif;padding:12px 12px 90px}
.card{background:var(--card);border-radius:16px;padding:16px;margin-bottom:12px}
h1{font-size:22px;margin-bottom:4px} h2{font-size:18px;margin-bottom:10px}
.muted{color:var(--muted);font-size:13px;line-height:1.6}
.balance{font-size:32px;color:var(--gold);font-weight:800}
button{background:var(--gold);color:#111;border:0;border-radius:12px;padding:12px 18px;font-size:16px;font-weight:700;width:100%;cursor:pointer;margin-top:10px}
button:disabled{opacity:.45;cursor:not-allowed}
button.secondary{background:#2a3352;color:#fff}
input{width:100%;padding:12px;border-radius:12px;border:1px solid #333;background:#0f1420;color:#fff;font-size:15px;margin-top:8px}
.row{display:flex;gap:8px}.row>*{flex:1}
.stat{background:#0f1420;border-radius:12px;padding:10px;text-align:center}
.stat b{display:block;font-size:18px;color:var(--gold)}
.task{display:flex;justify-content:space-between;align-items:center;gap:8px;background:#0f1420;border-radius:12px;padding:12px;margin-top:8px}
.task button{width:auto;margin:0;padding:8px 14px;font-size:14px}
.badge{background:#33270a;color:var(--gold);border-radius:20px;padding:4px 10px;font-size:12px}
#wheel{width:180px;height:180px;border-radius:50%;margin:12px auto;background:conic-gradient(#f5b301 0 45deg,#2a9df4 45deg 90deg,#22c55e 90deg 135deg,#e11d48 135deg 180deg,#f5b301 180deg 225deg,#2a9df4 225deg 270deg,#22c55e 270deg 315deg,#e11d48 315deg 360deg);display:flex;align-items:center;justify-content:center;transition:transform 4s cubic-bezier(.2,.8,.2,1)}
#wheel span{background:var(--bg);border-radius:50%;width:70px;height:70px;display:flex;align-items:center;justify-content:center;font-size:28px}
.tabs{position:fixed;bottom:0;right:0;left:0;background:#141a2e;display:flex;padding:8px 4px calc(8px + env(safe-area-inset-bottom))}
.tabs button{background:none;color:var(--muted);font-size:12px;padding:6px 2px;margin:0}
.tabs button.active{color:var(--gold)}
.view{display:none}.view.active{display:block}
.hidden{display:none!important}
.note{background:#33270a;border-radius:12px;padding:12px;font-size:13px;line-height:1.7;margin-bottom:12px}
details{background:#0f1420;border-radius:12px;padding:12px;margin-top:8px}
summary{cursor:pointer;font-weight:700}
</style>
</head>
<body>
<div id="gate" class="card hidden">
  <h2>🔒 اشتراك إجباري</h2>
  <p class="muted">قبل الدخول، لازم تشترك في قنوات البوت الرسمية (قنوات البوت ومصداقيته).</p>
  <div id="gateChannels"></div>
  <button id="gateCheck">✅ تحققت من الاشتراك</button>
</div>

<div id="app">
  <!-- الرئيسية -->
  <div class="view active" id="view-home">
    <div class="card"><div class="muted">رصيدك</div><div class="balance" id="balance">$0.000</div>
      <div class="row" style="margin-top:10px">
        <div class="stat"><span class="muted">تعدين يومي</span><b id="dailyMining">$0.02</b></div>
        <div class="stat"><span class="muted">نقاطك</span><b id="points">0</b></div>
        <div class="stat"><span class="muted">سرعة الإحالة</span><b id="speed">+0%</b></div>
      </div>
    </div>
    <div class="card"><h2>⛏️ التعدين</h2>
      <p class="muted" id="miningStatus">جلسة التعدين 24 ساعة. اضغط بدء، وبعد ما تخلص استلم أرباحك.</p>
      <p class="muted" id="miningTimer"></p>
      <button id="miningBtn">▶️ بدء التعدين</button>
      <button id="dailyBtn" class="secondary">🎁 مكافأة الدخول اليومية</button>
      <div id="reminder" class="note hidden" style="margin-top:10px">⏰ التعدين خلص! اضغط بدء تاني عشان تكمل.</div>
    </div>
    <div class="card"><h2>📊 إحصائيات عامة</h2>
      <p class="muted">عدد المستخدمين: <b id="totalUsers">0</b> — إجمالي السحب: <b id="totalWithdrawn">$0</b></p>
      <h2 style="margin-top:12px">✅ إثباتات السحب</h2><div id="proofs" class="muted">لا توجد إثباتات بعد.</div>
    </div>
  </div>

  <!-- المهام -->
  <div class="view" id="view-tasks">
    <div class="card"><h2>🎯 مهام النقاط</h2>
      <p class="muted">كل مهمة تعطيك <b id="taskReward">$0.001</b>. المهام المخفية من اللوحة لا تظهر هنا.</p>
      <div id="tasksList"></div>
      <div class="note" style="margin-top:12px">📌 المهام الإجبارية (قنوات الاشتراك) تظهر فقط أول ما تفتح البوت، وليست من مهام النقاط.</div>
    </div>
  </div>

  <!-- المسابقة -->
  <div class="view" id="view-contest">
    <div class="card"><h2>🏆 المسابقة الأسبوعية</h2>
      <p class="muted">أكثر ناس تجمع نقاط تكسب. نقاطك: <b id="myPoints">0</b> — ترتيبك: <b id="myRank">-</b></p>
      <div id="leaderboard"></div>
    </div>
    <div class="card"><h2>🎡 عجلة الحظ</h2>
      <div id="wheel"><span>🎡</span></div>
      <p class="muted" id="adsInfo">شاهد إعلانات لتأخذ لفة.</p>
      <p class="muted" id="spinsInfo"></p>
      <button id="adBtn" class="secondary">📺 شاهد إعلاناً</button>
      <button id="spinBtn">🎡 لف العجلة</button>
      <p class="muted" id="spinResult" style="margin-top:8px"></p>
    </div>
  </div>

  <!-- الإحالات -->
  <div class="view" id="view-refs">
    <div class="card"><h2>👥 الإحالات</h2>
      <p class="muted">كل إحالة تزيد سرعة التعدين <b id="refPct">10%</b>.</p>
      <p class="muted">عدد إحالاتك: <b id="refCount">0</b></p>
      <input id="refLink" readonly value="رابط الإحالة يظهر داخل تيليجرام">
      <button id="copyRef">📋 نسخ رابط الإحالة</button>
    </div>
  </div>

  <!-- السحب -->
  <div class="view" id="view-withdraw">
    <div class="card"><h2>💸 السحب</h2>
      <p class="muted">حد السحب الأدنى: <b id="minWithdraw">$0.05</b> — رصيدك: <b id="balance2">$0</b></p>
      <input id="wallet" placeholder="عنوان محفظتك">
      <button id="withdrawBtn">طلب سحب</button>
      <p class="muted" id="withdrawMsg" style="margin-top:8px"></p>
    </div>
  </div>

  <!-- الدعم -->
  <div class="view" id="view-support">
    <div class="card"><h2>💬 الدعم والأسئلة</h2>
      <a href="https://t.me/your_support" target="_blank"><button class="secondary">تواصل مع الدعم</button></a>
      <details><summary>كيف أسحب أرباحي؟</summary><p class="muted">لما رصيدك يوصل حد السحب، اكتب عنوان محفظتك واضغط طلب سحب.</p></details>
      <details><summary>كم أربح من التعدين؟</summary><p class="muted">التعدين اليومي الافتراضي 0.02$، ويزيد مع الإحالات.</p></details>
      <details><summary>المسابقة مقفلة، لماذا؟</summary><p class="muted">المسابقة تظهر فقط لما يفعلها الأدمن من لوحة التحكم.</p></details>
    </div>
  </div>
</div>

<div class="tabs">
  <button data-view="home" class="active">🏠<br>الرئيسية</button>
  <button data-view="tasks">🎯<br>المهام</button>
  <button data-view="contest" id="tabContest" class="hidden">🏆<br>المسابقة</button>
  <button data-view="refs">👥<br>الإحالات</button>
  <button data-view="withdraw">💸<br>السحب</button>
  <button data-view="support">💬<br>الدعم</button>
</div>

<script>
const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
if (tg) { tg.ready(); tg.expand(); }
const userId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user) ? String(tg.initDataUnsafe.user.id) : "demo";
let cfg = {daily_mining:0.02,task_reward:0.001,min_withdrawal:0.05,referral_percent:10,daily_bonus:0.002,mining_hours:24,wheel_prizes:[5,10,20,50,100],ads_per_spin:3,daily_spin_limit:5,contest_enabled:false,forced_channels:[],tasks:[]};
let state = {balance:0,points:0,mining_until:null,tasks_done:[],referrals:0,ads_progress:0,spins_free:0,spins_today:0};
let joined = {};

async function api(path, opts){
  try { const r = await fetch(path, opts); if(!r.ok) throw 0; return await r.json(); }
  catch(e){ return null; }
}
async function load(){
  const c = await api("/api/config");
  if (c) cfg = c;
  const s = await api("/api/state?user_id="+encodeURIComponent(userId));
  if (s && s.user) { state = Object.assign(state, s.user); renderStats(s); }
  renderAll();
}
function renderStats(s){
  document.getElementById("totalUsers").textContent = s.total_users || 0;
  document.getElementById("totalWithdrawn").textContent = "$"+(s.total_withdrawn||0);
  document.getElementById("proofs").textContent = (s.proofs && s.proofs.length) ? s.proofs.map(p=>"$"+p.amount+" — مقبول").join(" • ") : "لا توجد إثباتات بعد.";
  const lb = document.getElementById("leaderboard");
  lb.innerHTML = (s.leaderboard||[]).map((e,i)=>`<div class="task"><span>#${i+1} — مستخدم ${String(e.user_id).slice(-4)}</span><b>${e.points} نقطة</b></div>`).join("") || '<p class="muted">لا يوجد متصدرون بعد.</p>';
}
function renderAll(){
  document.getElementById("dailyMining").textContent = "$"+cfg.daily_mining;
  document.getElementById("taskReward").textContent = "$"+cfg.task_reward;
  document.getElementById("minWithdraw").textContent = "$"+cfg.min_withdrawal;
  document.getElementById("refPct").textContent = cfg.referral_percent+"%";
  document.getElementById("balance").textContent = "$"+Number(state.balance||0).toFixed(3);
  document.getElementById("balance2").textContent = "$"+Number(state.balance||0).toFixed(3);
  document.getElementById("points").textContent = state.points||0;
  document.getElementById("myPoints").textContent = state.points||0;
  document.getElementById("speed").textContent = "+"+((state.referrals||0)*cfg.referral_percent)+"%";
  document.getElementById("refCount").textContent = state.referrals||0;
  // المسابقة مخفية تماماً حتى التفعيل
  document.getElementById("tabContest").classList.toggle("hidden", !cfg.contest_enabled);
  document.getElementById("adsInfo").textContent = `شاهد ${cfg.ads_per_spin} إعلانات لتأخذ لفة مجانية. تقدمك: ${state.ads_progress||0} من ${cfg.ads_per_spin}.`;
  document.getElementById("spinsInfo").textContent = `لفات اليوم المتبقية: ${Math.max(0, cfg.daily_spin_limit-(state.spins_today||0))} من ${cfg.daily_spin_limit} — لفاتك المجانية: ${state.spins_free||0}`;
  // المهام: أسماؤها من اللوحة (cfg.tasks)
  const list = document.getElementById("tasksList");
  list.innerHTML = "";
  (cfg.tasks||[]).forEach(t=>{
    const done = (state.tasks_done||[]).includes(t.id);
    const d = document.createElement("div"); d.className="task";
    d.innerHTML = `<span>${t.kind==="ad"?"📺 ":""}${t.title}<br><span class="muted">+$${t.reward}</span></span>`;
    const b = document.createElement("button"); b.textContent = done ? "✓ تمت" : "تنفيذ"; b.disabled = done;
    b.onclick = async ()=>{ const r = await api("/api/task/complete",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId,task_id:t.id})}); if(r&&r.ok){state.balance=r.balance; state.tasks_done.push(t.id); renderAll();} else if(!r){ state.balance+=t.reward; state.tasks_done.push(t.id); renderAll(); } };
    d.appendChild(b); list.appendChild(d);
  });
  // بوابة الاشتراك الإجباري — تظهر أول دخول فقط
  const gate = document.getElementById("gate");
  const channels = cfg.forced_channels||[];
  if (channels.length && !window._gateDone) {
    gate.classList.remove("hidden");
    document.getElementById("gateChannels").innerHTML = channels.map((c,i)=>`<div class="task"><span>${c.name}</span><button onclick="window.open('${c.url}','_blank');joinedGate(${i})">اشترك</button></div>`).join("");
  } else gate.classList.add("hidden");
  // التعدين
  const btn = document.getElementById("miningBtn");
  if (state.mining_until) {
    const until = new Date(state.mining_until);
    if (new Date() < until) { btn.textContent = "⏳ التعدين شغال..."; btn.disabled = true; document.getElementById("miningTimer").textContent = "ينتهي: "+until.toLocaleString("ar"); }
    else { btn.textContent = "💰 استلم أرباح التعدين"; btn.disabled = false; document.getElementById("reminder").classList.remove("hidden"); }
  } else { btn.textContent = "▶️ بدء التعدين"; btn.disabled = false; }
}
window.joinedGate = function(i){ joined[i]=true; };
document.getElementById("gateCheck").onclick = ()=>{
  const channels = cfg.forced_channels||[];
  const missing = channels.filter((c,i)=>!joined[i]);
  if (missing.length){ alert("لازم تشترك في كل القنوات أولاً: "+missing.map(c=>c.name).join("، ")); return; }
  window._gateDone = true; renderAll();
};
document.getElementById("miningBtn").onclick = async ()=>{
  if (state.mining_until && new Date() >= new Date(state.mining_until)) {
    const r = await api("/api/mining/claim",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId})});
    if (r&&r.ok){ state.balance=r.balance; state.mining_until=null; document.getElementById("reminder").classList.add("hidden"); renderAll(); return; }
    if (!r){ state.balance+=cfg.daily_mining; state.mining_until=null; renderAll(); return; }
  }
  const r = await api("/api/mining/start",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId})});
  if (r&&r.ok){ state.mining_until=r.mining_until; renderAll(); }
  else if (!r){ state.mining_until = new Date(Date.now()+cfg.mining_hours*3600*1000).toISOString(); renderAll(); }
};
document.getElementById("dailyBtn").onclick = async ()=>{
  const r = await api("/api/daily-bonus",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId})});
  if (r&&r.ok){ state.balance=r.balance; renderAll(); alert("🎁 أخذت مكافأة اليوم: $"+r.reward); }
  else alert(r ? r.error : "أخذت مكافأة اليوم أصلاً");
};
document.getElementById("adBtn").onclick = async ()=>{
  const r = await api("/api/ad/watch",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId})});
  if (r&&r.ok){ state.ads_progress=r.ads_progress; if(r.granted_spin) state.spins_free++; renderAll(); alert(r.granted_spin?"🎉 أخذت لفة مجانية!":"شاهدت إعلاناً، تقدمك نحو اللفة زاد."); }
  else { state.ads_progress++; if(state.ads_progress>=cfg.ads_per_spin){state.ads_progress=0; state.spins_free++;} renderAll(); }
};
document.getElementById("spinBtn").onclick = async ()=>{
  if ((state.spins_today||0) >= cfg.daily_spin_limit){ alert("وصلت لحد اللفات اليومي"); return; }
  if ((state.spins_free||0) <= 0){ alert("ما عندكش لفات، شاهد إعلانات أولاً"); return; }
  const wheel = document.getElementById("wheel");
  wheel.style.transform = "rotate("+(1800+Math.random()*360)+"deg)";
  setTimeout(async ()=>{
    const r = await api("/api/wheel/spin",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId})});
    if (r&&r.ok){ state.spins_free--; state.spins_today++; state.points=r.points; document.getElementById("spinResult").textContent = r.prize ? `🎉 ربحت ${r.prize} نقطة!` : "حظ أوفر المرة الجاية"; renderAll(); }
    else { const p = cfg.wheel_prizes[Math.floor(Math.random()*cfg.wheel_prizes.length)]; state.spins_free--; state.spins_today++; state.points+=p; document.getElementById("spinResult").textContent = `🎉 ربحت ${p} نقطة!`; renderAll(); }
  }, 2000);
};
document.getElementById("withdrawBtn").onclick = async ()=>{
  const wallet = document.getElementById("wallet").value.trim();
  if (!wallet){ alert("اكتب عنوان محفظتك أولاً"); return; }
  const r = await api("/api/withdraw",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({user_id:userId,wallet})});
  if (r&&r.ok){ state.balance=0; document.getElementById("withdrawMsg").textContent = "✅ تم إرسال طلب السحب: $"+r.amount+" — قيد المراجعة."; renderAll(); }
  else document.getElementById("withdrawMsg").textContent = "❌ "+(r?r.error:"رصيدك أقل من حد السحب");
};
document.getElementById("copyRef").onclick = ()=>{
  const link = "https://t.me/" + (tg && tg.initDataUnsafe && tg.initDataUnsafe.bot ? "your_bot" : "your_bot") + "?start=ref_"+userId;
  document.getElementById("refLink").value = link;
  if (navigator.clipboard) navigator.clipboard.writeText(link);
  alert("تم نسخ رابط الإحالة");
};
document.querySelectorAll(".tabs button").forEach(b=>{
  b.onclick = ()=>{
    if (b.dataset.view==="contest" && !cfg.contest_enabled) return;
    document.querySelectorAll(".tabs button").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    document.querySelectorAll(".view").forEach(v=>v.classList.remove("active"));
    document.getElementById("view-"+b.dataset.view).classList.add("active");
  };
});
load();
</script>
</body>
</html>
"""

import json
import logging
import os
import random
import threading
from datetime import datetime, timedelta

from flask import Flask, Response, jsonify, request
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== بيانات المستخدمين (تُحفظ في data.json بجانب هذا الملف) =====
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


def load_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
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


# ===== سيرفر الميني آب =====
flask_app = Flask(__name__)


@flask_app.route("/")
def index():
    return Response(WEBAPP_HTML, mimetype="text/html")


@flask_app.route("/api/config")
def api_config():
    return jsonify({
        "daily_mining": DAILY_MINING,
        "task_reward": TASK_REWARD,
        "min_withdrawal": MIN_WITHDRAWAL,
        "referral_percent": REFERRAL_BONUS_PERCENT,
        "daily_bonus": DAILY_BONUS,
        "mining_hours": MINING_SESSION_HOURS,
        "wheel_prizes": WHEEL_PRIZES,
        "ads_per_spin": ADS_PER_SPIN,
        "daily_spin_limit": DAILY_SPIN_LIMIT,
        "contest_enabled": CONTEST_ENABLED,
        "forced_channels": FORCED_CHANNELS,
        "tasks": DEFAULT_TASKS,
        "support_url": SUPPORT_URL,
    })


@flask_app.route("/api/state")
def api_state():
    user_id = request.args.get("user_id", "demo")
    data = load_data()
    user = get_user(data, user_id)
    save_data(data)
    leaderboard = sorted(
        ((uid, u.get("points", 0)) for uid, u in data["users"].items()),
        key=lambda x: x[1], reverse=True,
    )[:10]
    return jsonify({
        "user": user,
        "total_users": len(data["users"]),
        "total_withdrawn": data.get("total_withdrawn", 0.0),
        "leaderboard": [{"user_id": uid, "points": pts} for uid, pts in leaderboard],
        "proofs": [w for w in data.get("withdrawals", []) if w.get("status") == "approved"][-10:],
    })


@flask_app.route("/api/mining/start", methods=["POST"])
def mining_start():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    if user.get("mining_until"):
        return jsonify({"ok": False, "error": "التعدين شغال أصلاً"}), 400
    until = datetime.utcnow() + timedelta(hours=MINING_SESSION_HOURS)
    user["mining_until"] = until.isoformat() + "Z"
    save_data(data)
    return jsonify({"ok": True, "mining_until": user["mining_until"]})


@flask_app.route("/api/mining/claim", methods=["POST"])
def mining_claim():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    if not user.get("mining_until"):
        return jsonify({"ok": False, "error": "ابدأ التعدين أولاً"}), 400
    until = datetime.fromisoformat(user["mining_until"].replace("Z", ""))
    if datetime.utcnow() < until:
        return jsonify({"ok": False, "error": "الجلسة لسه ما خلصتش"}), 400
    speed = 1 + user.get("referrals", 0) * REFERRAL_BONUS_PERCENT / 100
    reward = round(DAILY_MINING * speed, 6)
    user["balance"] = round(user.get("balance", 0.0) + reward, 6)
    user["mining_until"] = None
    save_data(data)
    return jsonify({"ok": True, "reward": reward, "balance": user["balance"]})


@flask_app.route("/api/daily-bonus", methods=["POST"])
def daily_bonus():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    today = datetime.utcnow().date().isoformat()
    if user.get("last_daily_bonus") == today:
        return jsonify({"ok": False, "error": "أخذت مكافأة اليوم أصلاً"}), 400
    user["last_daily_bonus"] = today
    user["balance"] = round(user.get("balance", 0.0) + DAILY_BONUS, 6)
    save_data(data)
    return jsonify({"ok": True, "reward": DAILY_BONUS, "balance": user["balance"]})


@flask_app.route("/api/task/complete", methods=["POST"])
def task_complete():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    task_id = body.get("task_id")
    if task_id in user.get("tasks_done", []):
        return jsonify({"ok": False, "error": "المهمة مكتملة أصلاً"}), 400
    user.setdefault("tasks_done", []).append(task_id)
    user["balance"] = round(user.get("balance", 0.0) + TASK_REWARD, 6)
    user["points"] = user.get("points", 0) + 10
    save_data(data)
    return jsonify({"ok": True, "reward": TASK_REWARD, "balance": user["balance"]})


@flask_app.route("/api/ad/watch", methods=["POST"])
def ad_watch():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    user["ads_progress"] = user.get("ads_progress", 0) + 1
    user["ads_today"] = user.get("ads_today", 0) + 1
    granted = False
    if user["ads_progress"] >= ADS_PER_SPIN:
        user["ads_progress"] = 0
        user["spins_free"] = user.get("spins_free", 0) + 1
        granted = True
    save_data(data)
    return jsonify({"ok": True, "granted_spin": granted, "ads_progress": user["ads_progress"]})


@flask_app.route("/api/wheel/spin", methods=["POST"])
def wheel_spin():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    if user.get("spins_today", 0) >= DAILY_SPIN_LIMIT:
        return jsonify({"ok": False, "error": "وصلت لحد اللفات اليومي"}), 400
    if user.get("spins_free", 0) <= 0:
        return jsonify({"ok": False, "error": "ما عندكش لفات، شاهد إعلانات أولاً"}), 400
    user["spins_free"] -= 1
    user["spins_today"] = user.get("spins_today", 0) + 1
    prize = random.choice(WHEEL_PRIZES + [0])  # 0 = حظ أوفر
    user["points"] = user.get("points", 0) + prize
    save_data(data)
    return jsonify({"ok": True, "prize": prize, "points": user["points"]})


@flask_app.route("/api/withdraw", methods=["POST"])
def withdraw():
    body = request.get_json(force=True, silent=True) or {}
    data = load_data()
    user = get_user(data, body.get("user_id", "demo"))
    if user.get("balance", 0.0) < MIN_WITHDRAWAL:
        return jsonify({"ok": False, "error": "رصيدك أقل من حد السحب"}), 400
    amount = user["balance"]
    user["balance"] = 0.0
    data.setdefault("withdrawals", []).append({
        "user_id": body.get("user_id", "demo"),
        "amount": amount,
        "wallet": body.get("wallet", ""),
        "status": "pending",
        "date": datetime.utcnow().isoformat() + "Z",
    })
    save_data(data)
    return jsonify({"ok": True, "amount": amount})


# ===== بوت تيليجرام =====
def is_admin(user_id: int) -> bool:
    return str(user_id) == str(ADMIN_ID) and ADMIN_ID != ""


async def check_subscribed(bot, user_id: int) -> list:
    """ترجع قائمة القنوات التي لم يشترك فيها المستخدم بعد."""
    missing = []
    for ch in FORCED_CHANNELS:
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
        f"💰 التعدين اليومي: ${DAILY_MINING}\n"
        f"🎯 كل مهمة: ${TASK_REWARD}\n"
        f"💸 حد السحب: ${MIN_WITHDRAWAL}\n"
        f"👥 كل إحالة: +{REFERRAL_BONUS_PERCENT}% سرعة\n\n"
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
        "تُضبط من أول هذا الملف."
    )
    await update.message.reply_text(text)


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ هذا الأمر للأدمن فقط.")
        return
    await update.message.reply_text(
        "📊 إحصائيات عامة:\n"
        f"• التعدين اليومي: ${DAILY_MINING}\n"
        f"• مكافأة المهمة: ${TASK_REWARD}\n"
        f"• حد السحب: ${MIN_WITHDRAWAL}\n"
        f"• المسابقة: {'مفعلة ✅' if CONTEST_ENABLED else 'غير مفعلة ❌'}\n"
        f"• إعلانات لكل لفة: {ADS_PER_SPIN}\n"
        f"• لفات اليوم: {DAILY_SPIN_LIMIT}\n\n"
        "(أرقام المستخدمين والسحب الكاملة موجودة في قاعدة بيانات السيرفر.)"
    )


async def contest_on(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    global CONTEST_ENABLED
    CONTEST_ENABLED = True
    await update.message.reply_text("✅ تم تفعيل المسابقة الأسبوعية، وظهر زرها في التطبيق.")


async def contest_off(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not is_admin(update.effective_user.id):
        return
    global CONTEST_ENABLED
    CONTEST_ENABLED = False
    await update.message.reply_text("⏸ تم إيقاف المسابقة الأسبوعية، واختفى زرها من التطبيق.")


def run_bot() -> None:
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("contest_on", contest_on))
    app.add_handler(CommandHandler("contest_off", contest_off))
    app.add_handler(CallbackQueryHandler(check_sub, pattern="^check_sub$"))
    logger.info("البوت يعمل... اضغط Ctrl+C للإيقاف.")
    app.run_polling()


# ===== التشغيل: السيرفر في خيط جانبي، والبوت في الخيط الرئيسي =====
if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    threading.Thread(
        target=lambda: flask_app.run(host="0.0.0.0", port=port, use_reloader=False, threaded=True),
        daemon=True,
    ).start()
    logger.info("السيرفر يعمل على المنفذ 5000.")
    run_bot()
