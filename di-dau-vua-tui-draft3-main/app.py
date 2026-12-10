"""Đi Đâu Vừa Túi – chạy: streamlit run app.py"""
import html
import math
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from PIL import Image

from core import (MODE_COL, ORIGIN_COL, STYLES, cost_parts, linkify, load_cities, money, rank, suggest_fix,
                  trip_len, upgrade, verdict)

# --- Cấu hình nhóm: để trống thì dòng tương ứng tự ẩn khỏi web ---
TEAM_NAME = ""       # ví dụ: "Vừa Túi Team"
MEMBERS = ""         # ví dụ: "Nguyễn Văn A, Trần Thị B, ..."
DATA_SOURCE = "Traveloka, Vexere, ĐSVN, Klook, Trip.com và cổng du lịch các tỉnh"
DATA_DATE = ""       # ví dụ: "05/12/2026"
COMMUNITY_CSV = Path(__file__).parent / "data" / "community.csv"  # góp ý của người dùng
COMMUNITY_IMG = Path(__file__).parent / "data" / "community_img"  # ảnh kèm góp ý
HERO_DIR = Path(__file__).parent / "static" / "hero"  # bỏ ảnh .jpg/.png/.webp vào đây để làm ảnh nền hero

STYLE_DESC = {
    "Tiết kiệm": "×0.8 · Homestay/hostel, ăn đồ địa phương, ưu tiên chỗ chơi miễn phí",
    "Vừa phải": "×1.0 · Cân bằng trải nghiệm và chi phí, khách sạn 2–3 sao",
    "Thoải mái": "×1.4 · Khách sạn tiện nghi, ăn uống thoải mái, nhiều trải nghiệm",
}
VERDICT = {
    "green": ("🟢", "Rất vừa túi"),
    "fit": ("🔵", "Vừa túi"),
    "yellow": ("🟡", "Sát túi"),
    "red": ("🔴", "Vượt túi"),
}
DONUT_COLORS = ["#2E4558", "#6889B2", "#B75F41", "#A9BCD6"]

st.set_page_config(page_title="Đi Đâu Vừa Túi", page_icon="🎒", layout="wide")

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
:root{--navy:#2E4558;--blue:#6889B2;--bg:#F6F6F3;--accent:#B75F41;--muted:#4A5D72;--ink:#16212C;--sky:#4E86B8;--soft:#5B6B7D;--green:#2F9E6B;--yellow:#D99A1E;--red:#E0605A;}
html,body,[class*="st-"],.stMarkdown,button,input,h1,h2,h4{font-family:'Be Vietnam Pro',sans-serif;}
[data-testid="stIconMaterial"]{font-family:'Material Symbols Rounded'!important;}
header[data-testid="stHeader"],footer,#MainMenu{display:none;}
.block-container{max-width:1180px;padding-top:1rem;padding-bottom:0;}
html{scroll-behavior:smooth;}
a{color:var(--accent);}
[data-testid="stWidgetLabel"] p{color:var(--navy);font-weight:600;}
[data-testid="stCaptionContainer"],.stRadio [data-testid="stCaptionContainer"] p{color:var(--soft)!important;}
/* hero */
.hero{position:relative;overflow:hidden;min-height:82vh;width:100vw;margin:-1rem 0 0 calc(50% - 50vw);color:#fff;background:var(--navy);}
[data-testid="stMain"]{overflow-x:hidden;}
.hero .slides{position:absolute;inset:0;animation:kb 2.6s ease-out both;}
.hero .slide{position:absolute;inset:0;background-size:cover;background-position:center;}
.hero .shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(15,25,35,.55) 0%,rgba(15,25,35,.1) 30%,rgba(15,25,35,.15) 60%,rgba(15,25,35,.55) 100%),linear-gradient(90deg,rgba(15,25,35,.45) 0%,transparent 60%);}
.hero .inner{position:relative;max-width:1180px;min-height:82vh;margin:0 auto;padding:26px 40px 170px;display:flex;flex-direction:column;}
.hero .body{margin:auto 0 0;}
.nav{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;}
.logo{font-weight:800;letter-spacing:.08em;font-size:1.05rem;color:#fff;}
.logo span{color:#F2B59E;}
.nav a{color:#fff;text-decoration:none;font-size:.92rem;margin-left:28px;opacity:.92;}
.nav a:hover{opacity:1;}
.nav a.navbtn{background:#fff;color:var(--ink)!important;padding:9px 20px;border-radius:999px;font-weight:700;opacity:1;}
.hero h1{font-size:clamp(2.8rem,7vw,5.6rem);line-height:1.02;font-weight:800;letter-spacing:-.035em;margin:0 0 18px;color:#fff;text-shadow:0 2px 24px rgba(0,0,0,.25);}
.hero p{font-size:1.12rem;max-width:560px;line-height:1.6;opacity:.95;}
/* thanh tìm kiếm đè lên ảnh hero */
.st-key-searchbar{position:relative;z-index:3;margin-top:-130px;background:rgba(255,255,255,.97);backdrop-filter:blur(10px);border-radius:24px;padding:18px 22px 6px;box-shadow:0 24px 50px rgba(15,25,35,.18);gap:6px;}
.st-key-searchbar [data-testid="stColumn"]+[data-testid="stColumn"]{border-left:1px solid #E7E9EE;padding-left:14px;}
.st-key-searchbar [data-testid="stWidgetLabel"] p{font-size:.82rem;}
.st-key-go,.st-key-go .stButton,.st-key-go button{width:100%!important;}
.st-key-go button{padding:.7rem 1rem;font-size:1rem;}
.st-key-style div[role="radiogroup"]{gap:8px;flex-wrap:wrap;}
.st-key-style div[role="radiogroup"] > div{margin:0;}
.st-key-style [data-testid="stRadioOption"]{border:1.5px solid #E1E4EA;border-radius:999px;padding:6px 16px;background:#fff;cursor:pointer;transition:.15s;}
.st-key-style div:has(input:checked) > [data-testid="stRadioOption"]{background:#E6EEF8;border-color:#B9CCE4;}
.st-key-style [data-testid="stRadioOption"] > div > div:first-child{display:none;}
.st-key-style [data-testid="stWidgetLabel"]{display:none;}
.st-key-style p{font-weight:600;color:var(--ink);}
.sb-note{color:var(--soft);font-size:.86rem;margin:2px 0 10px;}
.trust{display:flex;justify-content:center;flex-wrap:wrap;gap:12px 0;margin:34px 0 0;color:var(--muted);font-size:.92rem;}
.trust span{padding:0 26px;} .trust span+span{border-left:1px solid #D9DCE2;}
/* cảm hứng */
.big-head{text-align:center;margin:56px 0 34px;}
.big-head h2{font-size:clamp(2.4rem,5.6vw,4.4rem);font-weight:800;letter-spacing:-.035em;color:var(--ink);margin:8px 0 0;padding:0;line-height:1.05;}
.kicker{color:var(--sky);font-weight:700;letter-spacing:.14em;font-size:.78rem;text-transform:uppercase;}
.inspo{display:grid;grid-template-columns:1.1fr 1fr 1fr 1fr;gap:16px;align-items:center;}
.inspo h3{font-size:2rem;font-weight:800;letter-spacing:-.02em;color:var(--ink);line-height:1.1;margin:0 0 12px;padding:0;}
.inspo p{color:var(--muted);line-height:1.6;margin:0 0 20px;}
.dark-btn{display:inline-block;background:var(--ink);color:#fff!important;text-decoration:none;padding:12px 22px;border-radius:12px;font-weight:700;}
.tile{display:flex;align-items:flex-end;height:300px;border-radius:18px;background-size:cover;background-position:center;position:relative;overflow:hidden;text-decoration:none;color:#fff!important;transition:transform .3s;}
.tile:before{content:"";position:absolute;inset:0;background:linear-gradient(0deg,rgba(0,0,0,.6),transparent 55%);}
.tile div{position:relative;padding:16px 18px;} .tile b{display:block;font-size:1.1rem;} .tile span{font-size:.82rem;opacity:.9;}
.tile:hover{transform:translateY(-4px);}
.tile-note{text-align:right;color:var(--soft);font-size:.8rem;margin-top:8px;}
@media(max-width:900px){.inspo{grid-template-columns:1fr 1fr}.inspo-txt{grid-column:1/-1}.tile{height:220px}}
@media(max-width:760px){.nav .links a:not(.navbtn){display:none}.hero .inner{padding:22px 22px 150px}.st-key-searchbar{margin-top:-110px}.st-key-searchbar [data-testid="stColumn"]+[data-testid="stColumn"]{border:none;padding-left:0}.trust{flex-direction:column;align-items:center}.trust span+span{border:none}}
/* animation: khởi động, cuộn trang, nhảy tới mục */
@keyframes up{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:none}}
@keyframes kb{from{transform:scale(1.12);opacity:.3}to{transform:scale(1);opacity:1}}
@keyframes flash{0%,40%{color:var(--accent)}100%{color:var(--navy)}}
.hero .nav{animation:up .8s ease both;}
.hero h1{animation:up .9s .2s ease both;} .hero p{animation:up .9s .35s ease both;} .st-key-searchbar{animation:up .9s .5s ease both;}
/* hiện dần khi cuộn (JS gắn class .rv/.in) */
.js-rv .rv{opacity:0;transform:translateY(34px);transition:opacity .8s ease,transform .8s cubic-bezier(.2,.7,.2,1);}
.js-rv .rv.in{opacity:1;transform:none;}
/* nhấc lên khi hover */
.att,.cm-card,.formula>div,.ticket,.dark-btn,.stButton>button{transition:transform .25s ease,box-shadow .25s ease;}
.att:hover,.cm-card:hover,.formula>div:hover{transform:translateY(-5px);box-shadow:0 18px 36px rgba(15,25,35,.13);}
.ticket:hover{transform:translateY(-3px);box-shadow:0 22px 44px rgba(46,69,88,.18);}
.dark-btn:hover,.stButton>button:hover{transform:translateY(-2px);box-shadow:0 10px 22px rgba(15,25,35,.15);}
.tile:hover{box-shadow:0 20px 40px rgba(15,25,35,.25);}
/* nền xen kẽ giữa các mục, mép chéo/cong tràn hết bề ngang */
.st-key-band_rank,.st-key-band_calc,.st-key-band_cm{position:relative;isolation:isolate;}
.st-key-band_rank:before,.st-key-band_calc:before,.st-key-band_cm:before{content:"";position:absolute;z-index:-1;top:0;bottom:0;left:calc(50% - 50vw);width:100vw;}
.st-key-band_rank{margin-top:70px;padding:40px 0 110px;}
.st-key-band_rank:before{background:linear-gradient(180deg,#DCE7F3,#EAF0F8);clip-path:polygon(0 80px,100% 0,100% calc(100% - 80px),0 100%);}
.st-key-band_rank .sec-head{margin-top:60px;}
.st-key-band_calc{margin-top:70px;padding:30px 0 150px;}
.st-key-band_calc:before{background:linear-gradient(160deg,#22384A,#2E4558 60%,#3A5A74);border-radius:50% 50% 0 0/90px 90px 0 0;}
.st-key-band_calc .sec-head h2{color:#fff;} .st-key-band_calc .sec-head p{color:#C9D4E5;} .st-key-band_calc .kicker{color:#F2B59E;}
.st-key-band_calc [data-testid="stExpander"] details{background:#fff;border:none;border-radius:18px;}
.st-key-band_cm{margin-top:-90px;padding:10px 0 120px;}
.st-key-band_cm:before{background:#F4ECE2;border-radius:50% 50% 0 0/90px 90px 0 0;}
.st-key-band_cm [data-testid="stForm"]{background:#fff;border:none;border-radius:20px;box-shadow:0 10px 30px rgba(120,80,40,.08);}
.st-key-band_cm .kicker{color:var(--accent);}
}
.sec-head{scroll-margin-top:40px;} .sec-head:target h2{animation:flash 1.6s ease;}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
/* sections */
.sec-head{margin:84px 0 22px;}
.sec-head h2{color:var(--ink);font-size:clamp(2rem,4vw,3rem);font-weight:800;letter-spacing:-.03em;line-height:1.1;margin:8px 0 10px;padding:0;}
.sec-head p{color:var(--muted);max-width:720px;margin:0;}
.stButton > button{border-radius:999px;}
.stButton > button[kind="primary"]{padding:.7rem 1.6rem;font-weight:700;}
/* thẻ điểm đến: nút trong suốt phủ lên thẻ */
.dcard{background:#fff;border-radius:20px;padding:14px;border:1.5px solid #ECEEF2;transition:.2s;color:var(--ink);}
.dhead{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin:2px 4px 12px;}
.dhead>div{min-width:0;} .dhead b{display:block;font-size:1.15rem;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;} .dhead small{color:var(--soft);font-size:.82rem;}
.dimg{height:170px;border-radius:14px;background-size:cover;background-position:center;position:relative;}
.dimg span{position:absolute;left:10px;top:10px;background:rgba(255,255,255,.92);color:var(--ink);font-family:'JetBrains Mono',monospace;font-weight:700;font-size:.8rem;border-radius:999px;padding:3px 10px;}
.dmeta{display:flex;gap:18px;align-items:flex-end;margin:12px 4px 2px;}
.dmeta small{display:block;color:var(--soft);font-size:.74rem;} .dmeta b{font-family:'JetBrains Mono',monospace;font-size:.95rem;}
.dmeta .go{margin-left:auto;width:30px;height:30px;border-radius:50%;background:#EEF1F5;display:grid;place-items:center;font-weight:700;transition:.2s;}
.dcard.sel{border-color:var(--accent);box-shadow:0 0 0 3px rgba(183,95,65,.15);}
[class*="st-key-rk_"]{position:relative;gap:0;margin-bottom:6px;}
[class*="st-key-rk_"]:hover .dcard{box-shadow:0 16px 34px rgba(15,25,35,.12);transform:translateY(-3px);}
[class*="st-key-rk_"]:hover .go{background:var(--ink);color:#fff;}
[class*="st-key-pick_"]{position:absolute!important;inset:0;z-index:2;width:100%!important;height:100%!important;}
[class*="st-key-pick_"] .stButton,[class*="st-key-pick_"] button{width:100%!important;height:100%!important;opacity:0;cursor:pointer;}
[class*="st-key-rk_"]:has(button:focus-visible) .dcard{outline:3px solid var(--blue);}
.st-key-area button[kind^="pills"]{padding:6px 18px;}
.pos{color:var(--green);} .neg{color:var(--red);}
.badge{display:inline-block;white-space:nowrap;padding:4px 12px;border-radius:999px;font-size:.82rem;font-weight:600;}
.b-green{background:#E3F4EC;color:#1F7A52;} .b-fit{background:#E4EDF8;color:#33567F;} .b-yellow{background:#FBF0DA;color:#8A5E08;} .b-red{background:#FBE5E4;color:#B23B35;}
.hint{color:var(--muted);font-size:.95rem;margin:6px 0 4px;}
/* vé */
.ticket{display:flex;background:#fff;border-radius:22px;box-shadow:0 14px 34px rgba(46,69,88,.12);overflow:hidden;}
.t-photo{width:210px;background-size:cover;background-position:center;flex:none;}
.t-main{flex:1;padding:26px 30px;}
.t-stub{width:90px;padding:26px 18px;border-left:2px dashed #C9D4E5;position:relative;background:#FBFCFE;display:flex;flex-direction:column;justify-content:space-between;}
.t-stub:before,.t-stub:after{content:"";position:absolute;left:-13px;width:24px;height:24px;border-radius:50%;background:var(--bg);}
.t-stub:before{top:-12px;} .t-stub:after{bottom:-12px;}
.t-top{font-size:.75rem;letter-spacing:.2em;font-weight:700;color:var(--accent);}
.t-route{display:flex;align-items:center;gap:18px;margin:14px 0 6px;}
.t-route small{display:block;font-size:.7rem;color:var(--soft);letter-spacing:.12em;}
.t-route b{font-family:'JetBrains Mono',monospace;font-size:1.45rem;color:var(--navy);white-space:nowrap;}
.t-route .plane{flex:1;border-top:2px dashed #C9D4E5;position:relative;height:0;}
.t-route .plane span{position:absolute;left:50%;top:-15px;transform:translateX(-50%);background:#fff;padding:0 8px;color:var(--accent);font-size:1.2rem;}
.t-info{color:var(--muted);font-size:.92rem;margin-bottom:6px;}
.t-mode{display:inline-block;background:var(--bg);color:var(--navy);border-radius:999px;padding:4px 12px;font-size:.85rem;font-weight:600;margin-bottom:16px;}
.t-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px 24px;border-top:1px solid #E6ECF5;padding-top:16px;}
.t-grid small{display:block;font-size:.72rem;text-transform:uppercase;letter-spacing:.1em;color:var(--soft);}
.t-grid b{font-family:'JetBrains Mono',monospace;color:var(--navy);font-size:1.05rem;}
.t-grid em{display:block;font-style:normal;color:var(--soft);font-size:.8rem;}
.t-foot{margin-top:18px;font-weight:700;color:var(--navy);font-size:.9rem;}
.barcode{height:56px;background:repeating-linear-gradient(90deg,var(--navy) 0 2px,transparent 2px 4px,var(--navy) 4px 7px,transparent 7px 9px,var(--navy) 9px 10px,transparent 10px 13px);opacity:.85;border-radius:4px;}
@media(max-width:1000px){.t-photo{width:120px}}
@media(max-width:900px){.t-grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:760px){.ticket{flex-direction:column}.t-photo{width:auto;height:170px}.t-stub{width:auto;border-left:none;border-top:2px dashed #C9D4E5}.t-stub:before,.t-stub:after{display:none}}
.status{border-radius:16px;padding:16px 20px;font-weight:500;margin:16px 0;}
.s-green{background:#E3F4EC;color:#1F6E4A;border-left:5px solid var(--green);}
.s-fit{background:#E4EDF8;color:#2C4A6E;border-left:5px solid var(--blue);}
.s-yellow{background:#FBF0DA;color:#7A5206;border-left:5px solid var(--yellow);}
.s-red{background:#FBE5E4;color:#8F2925;border-left:5px solid var(--red);}
.fixbox{background:#fff;border-radius:20px;padding:22px 26px;border:2px solid #F2D3C7;margin-top:8px;}
.fixbox h4{color:var(--accent);margin:0 0 6px;padding:0;font-size:1.2rem;}
.fixbox p,.fixbox ol{color:var(--muted);}
.fixbox .tip{background:var(--bg);border-radius:12px;padding:12px 16px;color:var(--navy);font-weight:600;}
.bd{width:100%;margin-top:0!important;border-collapse:separate;border-spacing:0;background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 24px rgba(46,69,88,.08);margin-top:18px;}
.bd th{background:var(--navy);color:#fff;text-align:left;font-size:.8rem;letter-spacing:.06em;text-transform:uppercase;padding:12px 18px;}
.bd td{padding:13px 18px;border-top:1px solid #E6ECF5;color:var(--navy);vertical-align:top;}
.bd td small{display:block;color:var(--soft);font-size:.82rem;}
.bd .n{font-family:'JetBrains Mono',monospace;text-align:right;white-space:nowrap;font-weight:700;}
.bd tr.tot td{background:var(--bg);font-weight:800;}
.src{color:var(--soft);font-size:.82rem;margin-top:8px;word-break:break-word;}
.atts{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;}
.att{background:#fff;border-radius:18px;overflow:hidden;box-shadow:0 8px 24px rgba(46,69,88,.08);display:flex;}
.att .aimg{width:150px;flex:none;background:#DDE5F0 center/cover;}
.att .abody{padding:16px 18px;flex:1;min-width:0;}
.att .top{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;}
.att b{color:var(--navy);font-size:1.02rem;}
.att .price{font-family:'JetBrains Mono',monospace;font-weight:700;color:var(--accent);white-space:nowrap;}
.att .cat{display:inline-block;background:var(--bg);color:var(--navy);border-radius:999px;padding:2px 10px;font-size:.78rem;font-weight:600;margin:6px 0;}
.att p{color:var(--muted);font-size:.86rem;margin:4px 0 10px;line-height:1.5;}
.att a{font-weight:600;font-size:.88rem;margin-right:16px;text-decoration:none;}
@media(max-width:760px){.atts{grid-template-columns:1fr}.att{flex-direction:column}.att .aimg{width:auto;height:160px}}
/* cách tính */
.formula{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;}
.formula div{background:var(--bg);border-radius:16px;padding:16px 20px;color:var(--navy);}
.formula b{display:block;color:var(--accent);margin-bottom:4px;}
.formula code{background:none;color:var(--muted);font-family:'JetBrains Mono',monospace;font-size:.86rem;padding:0;white-space:normal;}
@media(max-width:760px){.formula{grid-template-columns:1fr}}
.note{color:var(--muted);font-size:.9rem;margin-top:14px;}
.cm-card{background:#fff;border-radius:16px;padding:16px 20px;box-shadow:0 6px 18px rgba(46,69,88,.06);margin-bottom:12px;}
/* footer */
.foot{position:relative;z-index:1;width:100vw;margin:-90px 0 0 calc(50% - 50vw);background:var(--navy);color:#DDE5F0;padding:80px max(44px,calc(50vw - 560px)) 30px;border-radius:50% 50% 0 0/70px 70px 0 0;}
.foot .logo{margin-bottom:12px;}
.foot .slogan{font-size:1.6rem;font-weight:800;color:#fff;margin:4px 0 18px;}
.foot p{max-width:720px;line-height:1.6;font-size:.95rem;}
.foot .dis{border-top:1px solid rgba(255,255,255,.18);margin-top:24px;padding-top:16px;font-size:.85rem;}
</style>
""")

df = load_cities()
atts = pd.read_csv("data/attractions.csv")
ss = st.session_state
ss.setdefault("searched", False)
ss.setdefault("show_fix", False)
ss.setdefault("style", "Vừa phải")
ss.setdefault("days", 3)
ss.setdefault("city", None)
ss.setdefault("show_all", False)


def cnt(x):
    """Số có hiệu ứng đếm chạy khi cuộn tới (JS ở cuối trang)."""
    return f'<span data-count="{round(x)}">{money(x)}</span>'


def section(anchor, kicker, title, desc=""):
    st.html(f'<div class="sec-head" id="{anchor}"><div class="kicker">{kicker}</div>'
            f'<h2>{title}</h2><p>{desc}</p></div>')


# ---------- Section 1: Header & Hero ----------
HERO_ART = """
<svg viewBox="0 0 1200 540" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6889B2"/><stop offset=".7" stop-color="#E8B9A0"/><stop offset="1" stop-color="#F3D9C4"/></linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4F7299"/><stop offset="1" stop-color="#2E4558"/></linearGradient></defs>
<rect width="1200" height="540" fill="url(#sky)"/>
<circle cx="930" cy="250" r="70" fill="#F6D7B0" opacity=".9"/>
<path d="M0 360 L140 250 L250 320 L390 190 L520 300 L640 230 L780 330 L900 210 L1040 300 L1200 230 L1200 540 L0 540Z" fill="#8FA6C4" opacity=".7"/>
<path d="M0 400 L180 300 L300 370 L460 280 L600 380 L760 300 L880 360 L1010 290 L1200 370 L1200 540 L0 540Z" fill="#5E7A9C"/>
<rect y="420" width="1200" height="120" fill="url(#sea)"/>
</svg>"""

photos = sorted(p.name for p in HERO_DIR.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}) \
    if HERO_DIR.exists() else []
if photos:
    # nhiều ảnh thì tự chuyển cảnh, mỗi ảnh 6 giây
    n, step = len(photos), 6
    pct = 100 / n
    css = "".join(f'.hero .slide:nth-child({i + 1}){{background-image:url("app/static/hero/{quote(f)}");'
                  f'animation-delay:{i * step}s;}}' for i, f in enumerate(photos))
    if n > 1:
        css += (f".hero .slide{{opacity:0;animation:heroFade {n * step}s infinite;}}"
                f"@keyframes heroFade{{0%{{opacity:0}}{pct * .15:.2f}%{{opacity:1}}{pct:.2f}%{{opacity:1}}"
                f"{pct * 1.15:.2f}%{{opacity:0}}100%{{opacity:0}}}}")
    slides = '<div class="slide"></div>' * n
else:
    css = f'.hero .slide{{background-image:url("data:image/svg+xml,{quote(HERO_ART.strip())}");}}'
    slides = '<div class="slide"></div>'
st.html(f"<style>{css}</style>")

st.html(f"""
<div class="hero" id="top"><div class="slides">{slides}</div><div class="shade"></div>
<div class="inner">
<div class="nav"><div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div class="links"><a href="#xep-hang">Điểm đến</a><a href="#cach-tinh">Cách tính</a><a href="#cong-dong">Cộng đồng</a><a href="#ve-nhom">Về dự án</a><a class="navbtn" href="#lap-du-toan">Lên kế hoạch</a></div></div>
<div class="body">
<h1>Lên kèo vi vu.<br>Không lo cháy túi.</h1>
<p>Muốn đi chơi mà chưa biết đi đâu? Để tụi mình lo! Nhập ngân sách và số ngày nghỉ, Đi Đâu Vừa Túi sẽ gợi ý những tọa độ vi vu khắp Việt Nam mà ví tiền vẫn chill.</p>
</div></div></div>
""")

# ---------- Section 2: Thiết lập chuyến đi (thanh tìm kiếm đè lên hero) ----------
st.html('<div id="lap-du-toan"></div>')
with st.container(key="searchbar"):
    c1, c2, c3, c4, c5 = st.columns([1.7, 0.9, 1.1, 0.9, 1.3], vertical_alignment="bottom")
    budget = c1.number_input("💰 Ngân sách cả nhóm (VNĐ)", min_value=0, step=500_000, value=None,
                             placeholder="Ví dụ: 5.000.000", key="budget")
    people = c2.number_input("👥 Số người", min_value=1, max_value=30, value=1, step=1, key="people")
    origin = c3.selectbox("📍 Xuất phát", ["Hà Nội", "TP.HCM"], key="origin")
    days = c4.number_input("📅 Số ngày", min_value=1, max_value=14, step=1, key="days")
    if c5.button("Tìm điểm đến →", type="primary", key="go"):
        ss.searched = True
        ss.show_fix = False
        ss.scroll_to = "xep-hang"
    style = st.radio("🎒 Phong cách chi tiêu", list(STYLES), key="style", horizontal=True)
    st.html(f'<p class="sb-note">{STYLE_DESC[style]}'
            f'{" · ≈ " + money(budget / people / days) + " VNĐ/người/ngày" if budget else ""}</p>')

if ss.searched and not budget:
    st.warning("Bạn chưa nhập ngân sách kìa, cho tụi mình một con số nhé!")

st.html("""<div class="trust">
<span>💸 Có bao nhiêu, đi bấy nhiêu</span><span>⚖️ Cân ví trước khi xách balo</span><span>🛠️ Thiếu tiền? Tụi mình chỉnh giúp</span>
</div>""")

AREA = {"Miền Bắc": {"Tây Bắc", "Đông Bắc Bộ", "Đồng bằng sông Hồng"}, "Miền Trung": {"Trung Bộ", "Tây Nguyên"},
        "Miền Nam": {"Nam Bộ"}}

# ---------- Cảm hứng: điểm rẻ nhất mỗi miền với kế hoạch mặc định ----------
base = rank(df, 0, "Hà Nội", 3, 1, "Vừa phải")
base = pd.concat([base[base["region"].isin(r)].head(1) for r in AREA.values()])
img = dict(zip(df["city"], df["image"]))
tiles = "".join(f'<a class="tile" href="#lap-du-toan" style="background-image:url(\'{img[r.city]}\')">'
                f'<div><b>{r.city}</b><span>Từ {cnt(r.total)} VNĐ/người</span></div></a>'
                for r in base.itertuples())
st.html(f"""<div class="big-head"><div class="kicker">Du lịch kiểu sinh viên</div><h2>Đi xa hơn. Lo ít hơn.</h2></div>
<div class="inspo"><div class="inspo-txt"><h3>Không chỉ là<br>một bảng giá</h3>
<p>Tụi mình cộng sẵn vé xe, phòng nghỉ, ăn uống và vui chơi, để bạn biết ngay chuyến đi có vừa túi không.</p>
<a class="dark-btn" href="#lap-du-toan">Lên kế hoạch →</a></div>{tiles}</div>
<p class="tile-note">Giá tham khảo cho 1 người, 3N2Đ, xuất phát từ Hà Nội, phong cách Vừa phải.</p>""")

# ---------- Section 3: Bảng xếp hạng ----------
ready = ss.searched and budget


def pick(c):
    ss.city = c
    ss.scroll_to = "ve"
    ss.show_fix = False


with st.container(key="band_rank"):
    section("xep-hang", "Bước 2",
            f"Với {money(budget)} VNĐ, bạn đi đâu được?" if ready else "Khám phá những điểm đến vừa túi tiền",
            "Khám phá chi phí tại các điểm đến khác nhau, từ lựa chọn tiết kiệm nhất đến những nơi cần ngân sách "
            "nhiều hơn, dựa trên kế hoạch của bạn.")
    if not ready:
        st.html('<p class="hint">👆 Nhập ngân sách ở thanh phía trên rồi bấm <b>Tìm điểm đến</b> để xem bảng xếp hạng.</p>')
    else:
        ranked = rank(df, budget, origin, days, people, style)
        ranked.index += 1  # hạng tính trên cả 17 điểm, giữ nguyên khi lọc vùng
        if ranked["total"].min() > budget:
            st.warning("Hình như ngân sách đang hơi khó chiều một chút! Bấm Sửa giúp tui để tụi mình tìm cách "
                       "điều chỉnh chuyến đi cho hợp ví hơn nha.")
        area = st.pills("Vùng miền", ["Tất cả", *AREA], default="Tất cả", key="area", label_visibility="collapsed")
        shown = ranked if area in (None, "Tất cả") else ranked[ranked["region"].isin(AREA[area])]
        st.html('<p class="hint">👇 Bấm vào một điểm đến để xem <b>Phiếu chuyến đi</b>, chi tiết chi phí và chỗ vui chơi.</p>')
        shown = shown if ss.show_all else shown.head(6)
        cols = st.columns(3, gap="medium")
        for n, (i, r) in enumerate(shown.iterrows()):
            icon, label = VERDICT[r["verdict"]]
            sign, cls = ("+", "pos") if r["diff"] >= 0 else ("−", "neg")
            with cols[n % 3], st.container(key=f"rk_{i}"):
                st.html(f'<div class="dcard {"sel" if r["city"] == ss.city else ""}">'
                        f'<div class="dhead"><div><b>{r["city"]}</b><small>{r["region"]}</small></div>'
                        f'<span class="badge b-{r["verdict"]}">{icon} {label}</span></div>'
                        f'<div class="dimg" style="background-image:url(\'{img[r["city"]]}\')"><span>#{i}</span></div>'
                        f'<div class="dmeta"><div><small>Tổng chi phí</small><b>{cnt(r["total"])}</b></div>'
                        f'<div><small>Còn dư/thiếu</small><b class="{cls}">{sign}{cnt(abs(r["diff"]))}</b></div>'
                        f'<span class="go">→</span></div></div>')
                st.button(f"Xem chi tiết {r['city']}", key=f"pick_{i}", on_click=pick, args=(r["city"],))
        st.button("Thu gọn, chỉ xem top 6" if ss.show_all else "Xem tất cả điểm đến", key="toggle_all",
                  on_click=lambda: ss.update(show_all=not ss.show_all))

# ---------- Section 4: Phiếu chuyến đi ----------
city = ss.city if ready else None
if city:
    row = df[df["city"] == city].iloc[0]
    parts = cost_parts(row, origin, days, people, style)
    total = sum(parts.values())
    diff = budget - total
    v = verdict(diff, budget)
    sign, cls = ("+", "pos") if diff >= 0 else ("−", "neg")
    mode = row[MODE_COL[origin]]

    section("ve", "Bước 3", "Phiếu chuyến đi của bạn")
    st.html(f"""
<div class="ticket"><div class="t-photo" style="background-image:url('{row["image"]}')"></div><div class="t-main">
<div class="t-top">PHIẾU CHUYẾN ĐI</div>
<div class="t-route"><div><small>TỪ</small><b>{origin.upper()}</b></div><div class="plane"><span>✈</span></div><div><small>ĐẾN</small><b>{city.upper()}</b></div></div>
<div class="t-info">{trip_len(days)} | {people} người | Phong cách {style}</div>
<div class="t-mode">🚍 Di chuyển: {mode} (khứ hồi)</div>
<div class="t-grid">
<div><small>Tổng chi phí cả chuyến</small><b>{cnt(total)} VNĐ</b><em>cho {people} người, {trip_len(days)}</em></div>
<div><small>Chia mỗi người</small><b>{cnt(total / people)} VNĐ</b><em>cho cả chuyến</em></div>
<div><small>Ngân sách cả nhóm</small><b>{cnt(budget)} VNĐ</b><em>≈ {money(budget / people)} VNĐ/người</em></div>
<div><small>Còn dư/thiếu</small><b class="{cls}">{sign}{cnt(abs(diff))} VNĐ</b><em>≈ {sign}{money(abs(diff) / people)} VNĐ/người</em></div>
</div>
<div class="t-foot">Đi Đâu Vừa Túi – Lên kèo vi vu, không lo cháy túi!</div>
</div>
<div class="t-stub"><div></div><div class="barcode"></div></div></div>
""")

    up = upgrade(row, budget, origin, days, people, style)
    spare = f"Cả nhóm còn dư {money(diff)} VNĐ (≈ {money(diff / people)} VNĐ/người)"
    extra = f", đủ để nâng lên mức {up} nếu muốn." if up else ", đủ để dự phòng chi phí phát sinh."
    msg = {
        "green": f"Chuyến này nằm gọn trong tầm tay! {spare}{extra}",
        "fit": f"Vừa túi! {spare}{extra}",
        "yellow": f"Sát túi! {spare}, hãy canh kỹ khoản ăn uống và mua sắm nhé.",
        "red": f"Ví đang khóc rồi 🥲 Cả nhóm thiếu {money(-diff)} VNĐ (≈ {money(-diff / people)} VNĐ/người). "
               "Thử bấm Sửa giúp tui để tụi mình tìm cách cứu nhé.",
    }[v]
    st.html(f'<div class="status s-{v}">{VERDICT[v][0]} {msg}</div>')

    # ---------- Section 5: Sửa giúp tui ----------
    if diff < 0:
        if st.button("🛠️ Sửa giúp tui", type="primary"):
            ss.show_fix = True
        if ss.show_fix:
            fix = suggest_fix(df, city, budget, origin, days, people, style)
            tip = fix[0] if fix else ("Tụi mình đã thử hết rồi mà vẫn chưa đủ 😅 Bạn thử tăng ngân sách "
                                      "một chút hoặc giảm số người nhé.")
            st.html(f"""<div class="fixbox"><h4>Thiếu {money(-diff)} VNĐ? Để tụi mình thử giúp.</h4>
<p style="margin:0">Tụi mình thử lần lượt vài cách điều chỉnh nhỏ và chọn cách đầu tiên đủ để vừa túi:</p>
<ol><li>Giảm phong cách chi tiêu xuống một bậc</li><li>Bớt 1 ngày</li><li>Chuyển sang điểm đến rẻ nhất trong bảng xếp hạng</li></ol>
<div class="tip">💡 {tip}</div></div>""")

            def apply_fix(changes):
                ss.update(changes)
                ss.show_fix = False

            b1, b2, _ = st.columns([1, 1, 2])
            if fix:
                b1.button("Áp dụng gợi ý này", type="primary", on_click=apply_fix, args=(fix[1],))
            b2.button("Giữ nguyên kế hoạch", on_click=lambda: ss.update(show_fix=False))

    # ---------- Chi tiết từng khoản + biểu đồ ----------
    k = STYLES[style]
    nights, rooms = max(days - 1, 0), math.ceil(people / 2)
    lines = [
        ("🚍 Di chuyển", f"{mode} · khứ hồi · giá vé thật, không nhân hệ số",
         f"{money(row[ORIGIN_COL[origin]])} × {people} người", parts["Di chuyển"]),
        ("🏨 Lưu trú", f"{nights} đêm · {rooms} phòng",
         f"{money(row['lodging_per_night'])} × {nights} đêm × {rooms} phòng × {k}", parts["Lưu trú"]),
        ("🍜 Ăn uống", f"{days} ngày",
         f"{money(row['food_per_day'])} × {days} ngày × {people} người × {k}", parts["Ăn uống"]),
        ("🎡 Vui chơi", f"{days} ngày · mức ước tính trung bình",
         f"{money(row['activity_per_day'])} × {days} ngày × {people} người × {k}", parts["Vui chơi"]),
    ]
    body = "".join(f"<tr><td><b>{a}</b><small>{b}</small></td><td>{c}</td><td class='n'>{money(v)}</td></tr>"
                   for a, b, c, v in lines)
    pie_col, table_col = st.columns([1, 1.7], gap="large")
    with pie_col:
        fig = go.Figure(go.Pie(labels=list(parts), values=list(parts.values()), hole=.62,
                               marker=dict(colors=DONUT_COLORS, line=dict(color="#fff", width=3)),
                               sort=False, textinfo="percent",
                               hovertemplate="%{label}: %{value:,.0f} VNĐ<extra></extra>"))
        fig.update_layout(height=340, margin=dict(t=30, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Be Vietnam Pro", color="#2E4558"),
                          title=dict(text="Phân bổ chi phí", x=.5, font=dict(size=15)),
                          legend=dict(orientation="h", y=-.08, x=.5, xanchor="center"),
                          separators=",.",
                          annotations=[dict(text=f"<b>{money(total)}</b><br>VNĐ", showarrow=False,
                                            font=dict(size=14, family="JetBrains Mono"))])
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with table_col:
        st.html(f"""<table class="bd"><tr><th>Khoản chi</th><th>Cách tính (hệ số {style} = {k})</th><th style="text-align:right">VNĐ</th></tr>
{body}<tr class="tot"><td>Tổng cộng</td><td></td><td class="n">{money(total)}</td></tr></table>
<div class="src">Số liệu {city}: {linkify(row["source_note"])}</div>""")

    # ---------- Địa điểm vui chơi ----------
    section("vui-choi", "Đến nơi rồi chơi gì?", f"Địa điểm vui chơi ở {city}",
            f"Giá vé tham khảo cho 1 người lớn. Khoản vui chơi ở trên là mức ước tính trung bình "
            f"{money(row['activity_per_day'])} VNĐ/người/ngày, không phải tổng vé các điểm dưới đây.")
    cards = ""
    for _, a in atts[atts["city"] == city].iterrows():
        q = quote(f"{a['place']}, {city}")
        price = "Miễn phí" if a["ticket_price"] == 0 else f"{money(a['ticket_price'])} VNĐ"
        note = a["source_note"] if isinstance(a["source_note"], str) else ""
        pic = a.get("image") if isinstance(a.get("image"), str) and a.get("image") else row["image"]  # thiếu ảnh thì dùng ảnh thành phố
        cards += (f'<div class="att"><div class="aimg" style="background-image:url(&quot;{html.escape(pic)}&quot;)"></div>'
                  f'<div class="abody"><div class="top"><b>{html.escape(a["place"])}</b><span class="price">{price}</span></div>'
                  f'<span class="cat">{html.escape(a["category"])}</span><p>{linkify(note)}</p>'
                  f'<a href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank">📍 Google Maps</a>'
                  f'<a href="https://www.google.com/search?tbm=isch&q={q}" target="_blank">🖼️ Xem ảnh</a></div></div>')
    st.html(f'<div class="atts">{cards}</div>' if cards else '<p class="hint">Chưa có dữ liệu địa điểm cho thành phố này.</p>')

# ---------- Section 6: Cách tính chi phí ----------
with st.container(key="band_calc"):
    section("cach-tinh", "Minh bạch", "Chi phí được tính như thế nào?",
            "Mỗi chuyến đi đều có nhiều khoản cần cân nhắc. Khám phá cách tụi mình ước tính chi phí di chuyển, "
            "lưu trú, ăn uống và vui chơi để lên kế hoạch vừa túi tiền nhé!")
    with st.expander("Xem cách tính chi tiết"):
        source = f" do nhóm tự tổng hợp từ {DATA_SOURCE}" if DATA_SOURCE else " do nhóm tự tổng hợp"
        date = f" vào ngày {DATA_DATE}" if DATA_DATE else ""
        st.html(f"""<div class="formula">
    <div><b>🚍 Di chuyển</b><code>giá vé khứ hồi mỗi người × số người (giá thật của máy bay, tàu, xe khách tùy tuyến; không nhân hệ số)</code></div>
    <div><b>🏨 Lưu trú</b><code>giá phòng mỗi đêm × số đêm × số phòng (2 người/phòng, làm tròn lên)</code></div>
    <div><b>🍜 Ăn uống</b><code>chi phí ăn mỗi ngày × số ngày × số người</code></div>
    <div><b>🎡 Vui chơi</b><code>mức vui chơi ước tính trung bình mỗi ngày × số ngày × số người</code></div>
    <div><b>🧮 Tổng chi phí</b><code>di chuyển + (lưu trú + ăn uống + vui chơi) × hệ số phong cách (0.8 / 1.0 / 1.4)</code></div>
    <div><b>⚖️ Còn dư/thiếu</b><code>ngân sách cả nhóm − tổng chi phí; chia số người ra mức mỗi người</code></div>
    </div>
    <p class="note"><b>Về dữ liệu:</b> Số liệu{source}{date}, chỉ mang tính tham khảo và dùng cho mục đích học tập. Ảnh thành phố từ Wikimedia Commons.</p>""")

# ---------- Section 7: Góp ý từ cộng đồng ----------
with st.container(key="band_cm"):
    section("cong-dong", "Góc cộng đồng", "Biết địa điểm nào hay? Chia sẻ cùng tụi mình nhé!",
            "Chia sẻ địa điểm yêu thích, chi phí tham khảo và trải nghiệm của bạn để giúp cộng đồng "
            "lên kế hoạch du lịch dễ dàng hơn.")
    CM_COLS = ["city", "place", "cost", "rating", "comment", "image"]


    def load_community():
        return pd.read_csv(COMMUNITY_CSV).reindex(columns=CM_COLS) if COMMUNITY_CSV.exists() \
            else pd.DataFrame(columns=CM_COLS)


    f_col, l_col = st.columns([1, 1.2], gap="large")
    with f_col, st.form("gop_y", clear_on_submit=True):
        f_city = st.selectbox("Thành phố", df["city"].tolist())
        f_place = st.text_input("Tên địa điểm", max_chars=80)
        f_cost = st.number_input("Chi phí tham khảo mỗi người (VNĐ)", min_value=0, max_value=50_000_000, step=10_000)
        f_rate = st.slider("Đánh giá", 1, 5, 5)
        f_cmt = st.text_area("Nhận xét", max_chars=300)
        f_img = st.file_uploader("Ảnh (không bắt buộc)", type=["jpg", "jpeg", "png", "webp"])
        if st.form_submit_button("Gửi góp ý", type="primary"):
            img_name, img_ok = "", True
            if f_img:
                try:
                    Image.open(f_img).verify()  # chặn file không phải ảnh đổi đuôi; giới hạn 5 MB ở config.toml
                except Exception:
                    img_ok = False
            if not f_place.strip():
                st.warning("Bạn nhập tên địa điểm giúp tụi mình nhé!")
            elif not img_ok:
                st.warning("Ảnh không hợp lệ, bạn chọn ảnh khác nhé!")
            else:
                # shortcut: lưu file CSV cạnh app; Streamlit Cloud xoá file này khi app khởi động lại, cần lâu dài thì chuyển sang Google Sheet
                if f_img:
                    COMMUNITY_IMG.mkdir(exist_ok=True)
                    img_name = uuid4().hex + Path(f_img.name).suffix.lower()
                    (COMMUNITY_IMG / img_name).write_bytes(f_img.getvalue())
                new = pd.DataFrame([[f_city, f_place.strip(), f_cost, f_rate, f_cmt.strip(), img_name]], columns=CM_COLS)
                pd.concat([load_community(), new]).to_csv(COMMUNITY_CSV, index=False)
                st.success("Cảm ơn bạn! Góp ý đã được ghi lại.")
    with l_col:
        cm_city = st.selectbox("Xem góp ý cho thành phố", df["city"].tolist(), key="cm_city")
        cm = load_community()
        cm = cm[cm["city"] == cm_city]
        if cm.empty:
            st.html(f'<p class="hint">Chưa có góp ý cho {cm_city}. Bạn là người đầu tiên nhé!</p>')
        for _, g in cm.iloc[::-1].head(10).iterrows():
            cmt = html.escape(g["comment"]) if isinstance(g["comment"], str) else ""
            st.html(f'<div class="cm-card"><b>{html.escape(str(g["place"]))}</b> · {cm_city}<br>'
                    f'💰 ~{money(g["cost"])} VNĐ/người · {"⭐" * int(g["rating"])}<br>'
                    f'<span style="color:var(--muted)">{"“" + cmt + "”" if cmt else ""}</span></div>')
            pic = COMMUNITY_IMG / Path(str(g["image"])).name if isinstance(g["image"], str) and g["image"] else None
            if pic and pic.exists():
                st.image(str(pic), width=320)
        st.caption("Chi phí do người dùng nhập chưa được kiểm chứng, nên chỉ hiển thị ở mục riêng, "
                   "không đưa vào phép tính ngân sách chính.")


# ---------- Hiệu ứng: hiện dần khi cuộn, đếm số chạy, tự cuộn tới bước tiếp theo ----------
st.html("""<script>
(function () {
  if (window.__ddvt) return; window.__ddvt = 1;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const SEL = '.sec-head,.big-head,.inspo-txt,.tile,.trust span,.dcard,.ticket,.status,.fixbox,.bd,' +
              '[data-testid="stPlotlyChart"],.att,.formula>div,.cm-card,.foot';
  document.documentElement.classList.add('js-rv');
  const fmt = n => Math.round(n).toLocaleString('de-DE');
  const countUp = el => {
    const v = +el.dataset.count, t0 = performance.now();
    const step = t => { const k = Math.min((t - t0) / 1100, 1);
      el.textContent = fmt(v * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  };
  const io = new IntersectionObserver(es => {
    let n = 0;
    es.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target; io.unobserve(el);
      if (el.dataset.count) return countUp(el);
      el.style.transitionDelay = (n++ % 6) * 90 + 'ms';
      el.classList.add('in');
      setTimeout(() => { el.classList.remove('rv', 'in'); el.style.transitionDelay = ''; }, 1400);
    });
  }, {threshold: .12});
  const scan = () => {
    document.querySelectorAll(SEL).forEach(el => {
      if (el.dataset.rv) return; el.dataset.rv = 1; el.classList.add('rv'); io.observe(el); });
    document.querySelectorAll('[data-count]:not([data-cv])').forEach(el => { el.dataset.cv = 1; io.observe(el); });
  };
  let t; new MutationObserver(() => { clearTimeout(t); t = setTimeout(scan, 60); })
    .observe(document.body, {childList: true, subtree: true});
  scan();
})();
</script>""", unsafe_allow_javascript=True)
target = ss.pop("scroll_to", None)
if target:
    ss.nonce = ss.get("nonce", 0) + 1
    st.html(f"""<script>/* {ss.nonce} */
setTimeout(() => document.getElementById("{target}")?.scrollIntoView({{behavior: "smooth", block: "start"}}), 250);
</script>""", unsafe_allow_javascript=True)

# ---------- Section 8: Về dự án & Footer ----------
team = f" của nhóm {TEAM_NAME}" if TEAM_NAME else ""
extra = (f"<p><b>Thành viên:</b> {MEMBERS}</p>" if MEMBERS else "") + \
        (f'<p style="font-size:.85rem">Nguồn dữ liệu: {DATA_SOURCE}'
         f'{" · Ngày lấy số liệu: " + DATA_DATE if DATA_DATE else ""}</p>' if DATA_SOURCE else "")
st.html(f"""<div class="foot" id="ve-nhom">
<div class="logo">ĐI ĐÂU <span>VỪA TÚI</span></div>
<div class="slogan">Đi xa hơn, lo ít hơn.</div>
<p>Đi Đâu Vừa Túi là dự án{team} môn Lập trình cho phân tích dữ liệu và tính toán khoa học, FTU. Tụi mình muốn việc lên kế hoạch du lịch bớt đau đầu và vừa với túi tiền của sinh viên.</p>
{extra}
<div class="dis">Chi phí trên website chỉ mang tính tham khảo, có thể thay đổi theo thời điểm và nhu cầu thực tế.</div>
</div>""")
