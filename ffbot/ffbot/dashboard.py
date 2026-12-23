import functools

from flask import (Flask, jsonify, redirect, render_template_string,
                   request, session, url_for)

from . import logbus

# ------- ক্রেডেনশিয়াল (কোডের ভেতরেই) -------
USERS = {
    "PARTHO": ("DEVPARTHO", "user"),
    "DEVPARTHO": ("DEVPARTHO", "admin"),
}
SECRET = "ffglory-partho-2026-x9"

LOGIN = """<!doctype html><title>Login</title>
<style>body{background:#0d0d0f;color:#e8e8e8;font:14px system-ui;display:grid;
place-items:center;height:100vh;margin:0}form{background:#17171c;padding:28px;
border-radius:12px;width:260px}input{width:100%;padding:9px;margin:6px 0 14px;
background:#0d0d0f;border:1px solid #2a2a33;color:#eee;border-radius:6px}
button{width:100%;padding:10px;background:#e63946;border:0;color:#fff;
border-radius:6px;font-weight:600;cursor:pointer}.e{color:#ff6b6b;font-size:13px}</style>
<form method="post"><h3>FF Glory Bot</h3>
<input name="u" placeholder="Username" autofocus>
<input name="p" type="password" placeholder="Password">
<button>Login</button>{% if err %}<p class=e>{{err}}</p>{% endif %}</form>"""

PAGE = """<!doctype html><title>FF Glory Bot</title>
<style>body{background:#0d0d0f;color:#e8e8e8;font:13px ui-monospace,monospace;padding:18px}
h2{margin:0 0 4px}small{color:#888}button{padding:7px 14px;margin-right:6px;
background:#1f1f27;border:1px solid #333;color:#eee;border-radius:6px;cursor:pointer}
button.a{background:#e63946;border-color:#e63946}table{border-collapse:collapse;
margin-top:12px;width:100%}td,th{padding:4px 10px;text-align:left;border-bottom:1px solid #222}
pre{background:#131318;padding:10px;height:180px;overflow:auto;border-radius:6px;
font-size:12px;color:#9fe8a0;margin-top:12px}input{padding:6px;background:#131318;
border:1px solid #333;color:#eee;border-radius:5px;width:130px}</style>
<h2>FF Glory Bot</h2><small>{{user}} ({{role}}) · <a href="/logout" style="color:#e63946">logout</a></small>
<p>পয়েন্ট <b id=p>0</b> · ম্যাচ <b id=m>0</b> · ক্যাপ শেষ <b id=d>0</b></p>
{% if role=='admin' %}
<button class=a onclick="post('/start')">START</button>
<button onclick="post('/stop')">STOP</button>
<button onclick="post('/reset')">RESET</button>
<div style="margin-top:10px">গিল্ড আইডি <input id=g> ক্যাপ <input id=c>
<button onclick="cfg()">সেভ</button></div>{% endif %}
<table id=t><tr><th>ডিভাইস</th><th>স্টেট</th><th>ম্যাচ</th><th>পয়েন্ট</th><th>এরর</th></tr></table>
<pre id=l></pre>
<script>
const post=u=>fetch(u,{method:'POST'});
const cfg=()=>fetch('/config',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({guild_id:g.value,cap:+c.value})});
async function tick(){const r=await fetch('/stats');if(r.status==403)return location='/';
const d=await r.json();p.textContent=d.points;m.textContent=d.matches;d.textContent=d.done;
t.innerHTML='<tr><th>ডিভাইস</th><th>স্টেট</th><th>ম্যাচ</th><th>পয়েন্ট</th><th>এরর</th></tr>'+
d.workers.map(w=>`<tr><td>${w.serial}</td><td>${w.state}</td><td>${w.matches}</td><td>${w.points}</td><td>${w.errors}</td></tr>`).join('');
const lg=await fetch('/logs');l.textContent=(await lg.json()).lines.join('\\n');l.scrollTop=1e9}
setInterval(tick,2000);tick();
</script>"""


def need(role="user"):
    def deco(fn):
        @functools.wraps(fn)
        def wrap(*a, **k):
            u = session.get("user")
            if not u:
                return redirect(url_for("login"))
            if role == "admin" and USERS[u][1] != "admin":
                return jsonify({"error": "admin only"}), 403
            return fn(*a, **k)
        return wrap
    return deco


def build(sup):
    app = Flask(__name__)
    app.secret_key = SECRET

    @app.route("/", methods=["GET"])
    def index():
        u = session.get("user")
        if not u:
            return redirect(url_for("login"))
        return render_template_string(PAGE, user=u, role=USERS[u][1])

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template_string(LOGIN, err=None)
        u = request.form.get("u", "").strip()
        p = request.form.get("p", "")
        if u in USERS and USERS[u][0] == p:
            session["user"] = u
            logbus.log(f"লগইন: {u}")
            return redirect(url_for("index"))
        return render_template_string(LOGIN, err="ভুল ইউজারনেম বা পাসওয়ার্ড")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/stats")
    @need()
    def stats():
        return jsonify(sup.snapshot())

    @app.route("/logs")
    @need("admin")
    def logs():
        return jsonify({"lines": logbus.tail()})

    @app.route("/start", methods=["POST"])
    @need("admin")
    def start():
        sup.start()
        return {"ok": 1}

    @app.route("/stop", methods=["POST"])
    @need("admin")
    def stop():
        sup.stop()
        return {"ok": 1}

    @app.route("/reset", methods=["POST"])
    @need("admin")
    def reset():
        sup.reset()
        return {"ok": 1}

    @app.route("/config", methods=["POST"])
    @need("admin")
    def config():
        d = request.get_json(force=True) or {}
        if d.get("guild_id"):
            sup.cfg["guild"]["id"] = str(d["guild_id"])
        if d.get("cap"):
            sup.cfg["farm"]["daily_cap_per_account"] = int(d["cap"])
        logbus.log(f"কনফিগ আপডেট: {d}")
        return {"ok": 1}

    return app
