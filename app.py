import streamlit as st
import requests
import random
import json
import csv
import io
import re
import time
import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

st.set_page_config(
    page_title="Pakadarpana",
    layout="centered",
    initial_sidebar_state="collapsed",
)
SS = st.session_state
IST = timezone(timedelta(hours=5, minutes=30))


def now_ist():
    return datetime.now(IST)


def render_brand_header(adm_usr):
    LB = chr(123)
    RB = chr(125)
    adm_badge = ""
    if adm_usr:
        adm_badge = (
            "<div style='background:#e8f5e9;color:#1b5e20;padding:4px 12px;"
            "border-radius:16px;font-size:13px;font-weight:700;"
            "border:1px solid #a5d6a7;'>🛡️ Admin: " + str(adm_usr) + "</div>"
        )
    parts = [
        "<link href='https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Playfair+Display:wght@600;700&display=swap' rel='stylesheet'>",
        "<style>",
        "[data-testid='stToolbar']" + LB + "display:none !important;visibility:hidden !important;height:0 !important;" + RB,
        "[data-testid='stToolbarActions']" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "[data-testid='stHeader']" + LB + "display:none !important;visibility:hidden !important;height:0 !important;" + RB,
        "[data-testid='stDecoration']" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "[data-testid='stStatusWidget']" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "[data-testid='stAppDeployButton']" + LB + "display:none !important;visibility:hidden !important;" + RB,
        ".stAppDeployButton" + LB + "display:none !important;visibility:hidden !important;" + RB,
        ".stActionButton" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "#MainMenu" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "header" + LB + "display:none !important;visibility:hidden !important;" + RB,
        "footer" + LB + "display:none !important;visibility:hidden !important;" + RB,
        ".block-container" + LB + "padding-top:0.6rem !important;padding-bottom:1rem !important;" + RB,
        "[data-testid='stVerticalBlock']" + LB + "gap:0.45rem !important;" + RB,
        "[data-testid='stRadio']" + LB + "margin-top:0px !important;margin-bottom:0px !important;padding-top:0px !important;padding-bottom:0px !important;" + RB,
        "div[role='radiogroup']" + LB + "padding-top:2px !important;padding-bottom:2px !important;margin:0px !important;" + RB,
        "hr" + LB + "margin-top:0.35rem !important;margin-bottom:0.35rem !important;" + RB,
        "@keyframes pkd_sway" + LB,
        "0%,100%" + LB + "transform:rotate(-4deg) scale(1);" + RB,
        "50%" + LB + "transform:rotate(5deg) scale(1.04);" + RB,
        RB,
        "@keyframes pkd_shimmer" + LB,
        "0%" + LB + "background-position:0% 50%;" + RB,
        "50%" + LB + "background-position:100% 50%;" + RB,
        "100%" + LB + "background-position:0% 50%;" + RB,
        RB,
        "@keyframes pkd_float_a" + LB,
        "0%,100%" + LB + "transform:translateY(0px) rotate(0deg);opacity:0.92;" + RB,
        "50%" + LB + "transform:translateY(-3.5px) rotate(4deg);opacity:1;" + RB,
        RB,
        "@keyframes pkd_float_b" + LB,
        "0%,100%" + LB + "transform:translateY(0px) rotate(0deg);opacity:0.88;" + RB,
        "50%" + LB + "transform:translateY(3px) rotate(-5deg);opacity:0.98;" + RB,
        RB,
        "@keyframes pkd_pulse_s" + LB,
        "0%,100%" + LB + "transform:scale(1);opacity:0.85;" + RB,
        "50%" + LB + "transform:scale(1.08);opacity:1;" + RB,
        RB,
        ".pkd-banner" + LB,
        "background:linear-gradient(135deg,#1b3b22 0%,#2d5a36 55%,#3e2723 100%);",
        "border-radius:14px;padding:14px 22px;margin-bottom:2px;",
        "box-shadow:0 6px 18px rgba(27,59,34,0.22);",
        "border:1px solid rgba(212,175,55,0.45);",
        "position:relative;overflow:hidden;",
        RB,
        ".pkd-top-row" + LB,
        "display:flex;align-items:center;justify-content:space-between;",
        "flex-wrap:wrap;gap:12px;",
        RB,
        ".pkd-brand-grp" + LB,
        "display:flex;align-items:center;gap:14px;",
        RB,
        ".pkd-right-grp" + LB,
        "display:flex;align-items:center;gap:12px;",
        RB,
        ".pkd-leaf-svg" + LB,
        "width:50px;height:50px;flex-shrink:0;",
        "animation:pkd_sway 4.2s ease-in-out infinite;",
        "transform-origin:15% 85%;",
        "filter:drop-shadow(0 3px 5px rgba(0,0,0,0.38));",
        RB,
        ".pkd-spice-svg" + LB,
        "width:132px;height:44px;flex-shrink:0;",
        "filter:drop-shadow(0 2px 4px rgba(0,0,0,0.3));",
        RB,
        ".pkd-fl-a" + LB + "animation:pkd_float_a 4.6s ease-in-out infinite;transform-origin:center;" + RB,
        ".pkd-fl-b" + LB + "animation:pkd_float_b 5.2s ease-in-out infinite;transform-origin:center;" + RB,
        ".pkd-fl-c" + LB + "animation:pkd_pulse_s 3.8s ease-in-out infinite;transform-origin:center;" + RB,
        ".pkd-title-txt" + LB,
        "font-family:'Cinzel','Playfair Display','Georgia',serif !important;",
        "font-size:32px !important;font-weight:700 !important;letter-spacing:3.2px !important;margin:0 !important;",
        "background:linear-gradient(90deg,#fff8e7,#ffd54f,#a5d6a7,#fff8e7);",
        "background-size:250% auto;",
        "-webkit-background-clip:text;-webkit-text-fill-color:transparent;",
        "animation:pkd_shimmer 5s linear infinite;",
        "line-height:1.15;",
        "font-variant-ligatures:none;",
        RB,
        ".pkd-sub-txt" + LB,
        "color:#e8f5e9;font-size:13.5px;margin-top:4px;font-weight:400;",
        "letter-spacing:0.35px;opacity:0.95;",
        RB,
        "</style>",
        "<div class='pkd-banner'>",
        "<div class='pkd-top-row'>",
        "<div class='pkd-brand-grp'>",
        "<svg class='pkd-leaf-svg' viewBox='0 0 72 72' xmlns='http://www.w3.org/2000/svg'>",
        "<defs>",
        "<linearGradient id='cfLeaf1' x1='0%' y1='100%' x2='100%' y2='0%'>",
        "<stop offset='0%' stop-color='#1b5e20'/>",
        "<stop offset='55%' stop-color='#43a047'/>",
        "<stop offset='100%' stop-color='#81c784'/>",
        "</linearGradient>",
        "<linearGradient id='cfLeaf2' x1='0%' y1='100%' x2='100%' y2='0%'>",
        "<stop offset='0%' stop-color='#2e7d32'/>",
        "<stop offset='60%' stop-color='#66bb6a'/>",
        "<stop offset='100%' stop-color='#a5d6a7'/>",
        "</linearGradient>",
        "</defs>",
        "<path d='M10 62 Q16 54 22 46' stroke='#8d6e63' stroke-width='2.6' fill='none' stroke-linecap='round'/>",
        "<path d='M16 52 C10 38 14 22 25 14 C31 9 39 7 45 6 C44 13 43 22 38 31 C32 42 23 49 16 52 Z' fill='url(#cfLeaf1)' stroke='#c8e6c9' stroke-width='1.1'/>",
        "<path d='M16 52 Q30 30 44 7' stroke='#e8f5e9' stroke-width='1.3' fill='none' stroke-linecap='round'/>",
        "<path d='M23 41 Q19 34 16 29 M28 33 Q23 26 20 20 M33 25 Q29 19 27 14 M26 39 Q33 37 37 33 M31 30 Q37 28 40 24' stroke='#c8e6c9' stroke-width='0.95' fill='none' stroke-linecap='round' opacity='0.85'/>",
        "<path d='M18 54 C30 56 46 51 56 39 C61 33 65 25 67 18 C59 19 49 21 39 27 C28 33 21 44 18 54 Z' fill='url(#cfLeaf2)' stroke='#fff8e7' stroke-width='1.2'/>",
        "<path d='M18 54 Q42 37 66 19' stroke='#fff8e7' stroke-width='1.4' fill='none' stroke-linecap='round'/>",
        "<path d='M28 47 Q27 39 30 34 M36 41 Q35 33 38 28 M45 35 Q44 28 47 23 M32 45 Q40 47 46 44 M41 39 Q49 40 54 37 M50 32 Q56 33 60 30' stroke='#e8f5e9' stroke-width='1.0' fill='none' stroke-linecap='round' opacity='0.9'/>",
        "<ellipse cx='17' cy='53' rx='4.2' ry='3.5' transform='rotate(-20 17 53)' fill='#b71c1c' stroke='#ffd54f' stroke-width='1.0'/>",
        "<ellipse cx='22' cy='56' rx='3.8' ry='3.2' transform='rotate(15 22 56)' fill='#d32f2f' stroke='#ffd54f' stroke-width='1.0'/>",
        "<circle cx='14' cy='48' r='2.8' fill='#f57f17' stroke='#fff8e7' stroke-width='0.8'/>",
        "</svg>",
        "<span class='pkd-title-txt'>P&#257;KADARPANA</span>",
        "</div>",
        "<div class='pkd-right-grp'>",
        "<svg class='pkd-spice-svg' viewBox='0 0 148 46' xmlns='http://www.w3.org/2000/svg'>",
        "<g class='pkd-fl-a'>",
        "<ellipse cx='22' cy='24' rx='10' ry='7' transform='rotate(-28 22 24)' fill='#4e342e' stroke='#d7ccc8' stroke-width='1.1'/>",
        "<path d='M14 28 Q22 21 30 20' stroke='#271815' stroke-width='1.5' fill='none' stroke-linecap='round'/>",
        "<path d='M14 28 Q22 22 30 20' stroke='#d7ccc8' stroke-width='0.6' fill='none' opacity='0.7'/>",
        "<ellipse cx='38' cy='15' rx='8.5' ry='5.8' transform='rotate(22 38 15)' fill='#5d4037' stroke='#ffd54f' stroke-width='1.0'/>",
        "<path d='M31 12 Q38 17 45 18' stroke='#271815' stroke-width='1.3' fill='none' stroke-linecap='round'/>",
        "</g>",
        "<g class='pkd-fl-b'>",
        "<path d='M64 28 C64 19 72 13 82 14 C89 15 93 20 93 25 C93 31 85 35 75 34 C68 33 64 31 64 28 Z' fill='#81c784' stroke='#e8f5e9' stroke-width='1.1'/>",
        "<path d='M66 27 Q78 21 91 24 M67 30 Q79 27 90 27' stroke='#388e3c' stroke-width='0.9' fill='none' stroke-linecap='round' opacity='0.75'/>",
        "<path d='M78 14 C78 9 85 6 93 8 C98 9 101 13 100 17 C99 21 92 23 84 21 C80 20 78 17 78 14 Z' fill='#a5d6a7' stroke='#fff8e7' stroke-width='1.0'/>",
        "<path d='M80 14 Q90 12 98 15' stroke='#2e7d32' stroke-width='0.8' fill='none' opacity='0.7'/>",
        "</g>",
        "<g class='pkd-fl-c'>",
        "<circle cx='116' cy='16' r='4.6' fill='#212121' stroke='#9e9e9e' stroke-width='0.9'/>",
        "<circle cx='114.5' cy='14.5' r='1.3' fill='#bdbdbd' opacity='0.75'/>",
        "<circle cx='129' cy='25' r='5.2' fill='#1a1a1a' stroke='#bcaaa4' stroke-width='0.9'/>",
        "<circle cx='127.2' cy='23.2' r='1.5' fill='#d7ccc8' opacity='0.75'/>",
        "<circle cx='114' cy='32' r='3.9' fill='#263238' stroke='#90a4ae' stroke-width='0.8'/>",
        "<circle cx='112.8' cy='30.8' r='1.1' fill='#cfd8dc' opacity='0.7'/>",
        "<circle cx='52' cy='33' r='3.5' fill='#212121' stroke='#9e9e9e' stroke-width='0.8'/>",
        "<circle cx='51' cy='32' r='1.0' fill='#e0e0e0' opacity='0.7'/>",
        "</g>",
        "</svg>",
        adm_badge,
        "</div>",
        "</div>",
        "<div class='pkd-sub-txt'>",
        "✨ Pure Artisanal Spices &amp; Estate Coffee — ",
        "from our farm in Chikmagalur to your Kitchen",
        "</div>",
        "</div>",
    ]
    st.markdown("".join(parts), unsafe_allow_html=True)


SHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
FARM_FOLDER_ID = "1N10NLwa0ho2EIGjCOq8MmBn-YN-vLpXZ"
PROD_FOLDER_ID = "15_x7mZ0UMVny0TDjivHSLUajeiZ4w-_a"
ADMINS = ["MRM", "HNR", "SRS", "ABS"]
ADM_SALT = "pkd_salt_2026_"
ADM_HASH = "5f3594c833120fef616e7b311a3901cdc15a6601b235e63a1125f5e25d9a6829"


def _sec(key_name, default_val=""):
    try:
        if key_name in st.secrets:
            val = st.secrets[key_name]
            return str(val).strip() if val is not None else default_val
    except Exception:
        pass
    try:
        val = st.secrets.get(key_name, default_val)
        return str(val).strip() if val is not None else default_val
    except Exception:
        return default_val


def verify_admin_pwd(raw_pwd):
    sec_p = _sec("ADMIN_PASSWORD", "")
    if sec_p and raw_pwd == sec_p:
        return True
    salted = (ADM_SALT + str(raw_pwd)).encode("utf-8")
    digest = hashlib.sha256(salted).hexdigest()
    return digest == ADM_HASH


if "img_ver" not in SS:
    SS.img_ver = now_ist().strftime("%H%M%S")

CDN = "https://lh3.googleusercontent.com/d/"


def scan_gdrive_folder(folder_id):
    hdr = dict()
    hdr["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    u_emb = (
        "https://drive.google.com/embeddedfolderview?id="
        + folder_id
        + "#list"
    )
    u_pub = "https://drive.google.com/drive/folders/" + folder_id
    items = []
    seen = []
    for u in [u_emb, u_pub]:
        try:
            r = requests.get(u, headers=hdr, timeout=10)
            if r.status_code != 200:
                continue
            txt = r.text
            if "entry-" in txt:
                chunks = txt.split("entry-")
                chunks.pop(0)
                for ch in chunks:
                    m_id = re.match(r"([A-Za-z0-9_-]+)", ch)
                    m_t = re.search(r'flip-entry-title">([^<]+)<', ch)
                    if m_id:
                        fid = m_id.group(1)
                        tnm = m_t.group(1).strip() if m_t else fid
                        if (
                            len(fid) >= 25
                            and fid != folder_id
                            and fid not in seen
                        ):
                            seen.append(fid)
                            items.append(dict(id=fid, name=tnm))
            for m in re.finditer(r'"([A-Za-z0-9_-]{28,35})"', txt):
                fid = m.group(1)
                if (
                    fid != folder_id
                    and fid not in seen
                    and not fid.startswith("0B")
                ):
                    pos = m.start()
                    win = txt[pos : pos + 350]
                    if (
                        "image/" in win
                        or ".jpg" in win.lower()
                        or ".png" in win.lower()
                        or ".jpeg" in win.lower()
                        or ".webp" in win.lower()
                    ):
                        seen.append(fid)
                        items.append(dict(id=fid, name=fid))
        except Exception:
            pass
        if items:
            break
    if not items:
        try:
            w_url = _sec("GSHEET_WEBHOOK_URL", "")
            if w_url:
                pr = dict(action="folder_files", folder_id=folder_id)
                r = requests.get(w_url, params=pr, timeout=10)
                if r.status_code == 200:
                    d_list = r.json()
                    if isinstance(d_list, list):
                        for d in d_list:
                            fid = str(d.get("id", ""))
                            fnm = str(d.get("name", ""))
                            if fid and fid not in seen:
                                seen.append(fid)
                                items.append(dict(id=fid, name=fnm))
        except Exception:
            pass
    return items


@st.cache_data(ttl=60)
def fetch_prod_images(ver_tag):
    img_map = dict()
    img_map["HERO"] = "19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo"
    img_map["CARD"] = "18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi"
    img_map["PEPP"] = "1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf"
    img_map["CINN"] = "1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo"
    img_map["CLOV"] = "1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd"
    img_map["COFF"] = "13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53"
    f_list = scan_gdrive_folder(PROD_FOLDER_ID)
    for item in f_list:
        fid = item["id"]
        tnm = item["name"].lower()
        if "all" in tnm or "hero" in tnm or "banner" in tnm or "group" in tnm:
            img_map["HERO"] = fid
        elif "cardamom" in tnm or "elakki" in tnm:
            img_map["CARD"] = fid
        elif "pepper" in tnm or "menasu" in tnm:
            img_map["PEPP"] = fid
        elif "cinnamon" in tnm or "chakke" in tnm:
            img_map["CINN"] = fid
        elif "clove" in tnm or "lavanga" in tnm:
            img_map["CLOV"] = fid
        elif "coffee" in tnm or "kaapi" in tnm:
            img_map["COFF"] = fid
    sfx = "?v=" + str(ver_tag)
    out = dict()
    out["HERO"] = CDN + img_map["HERO"] + "=w1200" + sfx
    out["CARD"] = CDN + img_map["CARD"] + "=w800" + sfx
    out["PEPP"] = CDN + img_map["PEPP"] + "=w800" + sfx
    out["CINN"] = CDN + img_map["CINN"] + "=w800" + sfx
    out["CLOV"] = CDN + img_map["CLOV"] + "=w800" + sfx
    out["COFF"] = CDN + img_map["COFF"] + "=w800" + sfx
    return out


P_IMGS = fetch_prod_images(SS.img_ver)
I_HERO = P_IMGS["HERO"]
I_CARD = P_IMGS["CARD"]
I_PEPP = P_IMGS["PEPP"]
I_CINN = P_IMGS["CINN"]
I_CLOV = P_IMGS["CLOV"]
I_COFF = P_IMGS["COFF"]


@st.cache_data(ttl=60)
def fetch_farm_gallery(ver_tag):
    f_list = scan_gdrive_folder(FARM_FOLDER_ID)
    out = []
    for item in f_list:
        fid = item["id"]
        u_img = CDN + fid + "=w1000?v=" + str(ver_tag)
        if u_img not in out:
            out.append(u_img)
    return out


def mk_opt(oid, label, weight_g, price):
    o = dict()
    o["id"] = oid
    o["label"] = label
    o["weight"] = str(weight_g) + "g"
    o["price"] = float(price)
    return o


def to_num(val_str, default_val):
    try:
        clean_s = "".join(
            ch for ch in str(val_str) if ch.isdigit() or ch == "."
        )
        return float(clean_s) if clean_s else float(default_val)
    except Exception:
        return float(default_val)


def fetch_sheet_grid():
    ts_bust = now_ist().strftime("%Y%m%d%H%M%S")
    u_base = "https://docs.google.com/spreadsheets/d/" + SHEET_ID
    u1 = (
        u_base
        + "/gviz/tq?tqx=out:csv&sheet=Product%20Catalog&cb="
        + ts_bust
    )
    u2 = u_base + "/gviz/tq?tqx=out:csv&cb=" + ts_bust
    for url in [u1, u2]:
        try:
            r = requests.get(url, timeout=8)
            if r.status_code == 200 and "Table 1" in r.text:
                f = io.StringIO(r.text)
                return list(csv.reader(f))
        except Exception:
            pass
    try:
        w_url = _sec("GSHEET_WEBHOOK_URL", "")
        if w_url:
            pr = dict(action="catalog", cb=ts_bust)
            r = requests.get(w_url, params=pr, timeout=8)
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, list) and len(data) > 5:
                    return data
    except Exception:
        pass
    return []


def get_catalog():
    grid = fetch_sheet_grid()
    t1_stock = dict()
    t1_pkg = dict()
    t2_rows = []
    if grid:
        mode = 0
        for row in grid:
            cells = [str(c).strip() for c in row]
            joined = " ".join(cells)
            if not joined.strip():
                continue
            if "Table 1" in joined:
                mode = 1
                continue
            if "Table 2" in joined:
                mode = 2
                continue
            non_empty = [c for c in cells if c != ""]
            if not non_empty:
                continue
            first_c = non_empty.pop(0)
            if first_c.lower() in ["sl", "products", "product"]:
                continue
            if not non_empty:
                continue
            if first_c.isdigit():
                prod_c = non_empty.pop(0) if non_empty else ""
            else:
                prod_c = first_c
            if prod_c.lower() in ["products", "product", ""]:
                continue
            if mode == 1:
                avail_c = non_empty.pop(0) if non_empty else ""
                pkg_c = non_empty.pop(0) if non_empty else "250g"
                k = prod_c.lower()
                d_low = avail_c.lower()
                is_in = ("in stock" in d_low) and ("not" not in d_low)
                t1_stock[k] = is_in
                t1_pkg[k] = pkg_c
            elif mode == 2:
                wt_c = non_empty.pop(0) if non_empty else "250"
                pr_c = non_empty.pop(0) if non_empty else "200"
                rec = dict()
                rec["name"] = prod_c
                rec["wt"] = int(to_num(wt_c, 250))
                rec["price"] = to_num(pr_c, 200)
                t2_rows.append(rec)
    if not t1_stock:
        t1_stock["coffee"] = True
        t1_stock["black pepper"] = True
        t1_stock["cardamom"] = True
        t1_stock["cinnamon"] = False
        t1_stock["clove"] = False
    if not t2_rows:
        t2_rows.append(dict(name="Coffee 100% Pure", wt=250, price=250.0))
        t2_rows.append(dict(name="Coffee 90% 10% Blend", wt=250, price=200.0))
        t2_rows.append(dict(name="Coffee 80% 20% Blend", wt=250, price=200.0))
        t2_rows.append(dict(name="Black Pepper", wt=250, price=300.0))
        t2_rows.append(dict(name="Cardamom", wt=100, price=500.0))
        t2_rows.append(dict(name="Cardamom", wt=50, price=250.0))
    meta_list = []
    m1 = dict(key="coffee", id="COFFEE", name="Chikmagalur Filter Coffee")
    m1["badge"] = "☕ Shade-Grown Estate Roast"
    m1["tag"] = "South Indian Artisanal Blend"
    m1["desc"] = "Slow-roasted highland beans for rich aroma."
    m1["img"] = I_COFF
    meta_list.append(m1)
    m2 = dict(key="black pepper", id="PEPPER", name="Black Pepper")
    m2["badge"] = "🔥 High-Piperine Harvest"
    m2["tag"] = "Sun-Dried Estate Black Gold"
    m2["desc"] = "Vine-ripened and sun-dried for bold heat."
    m2["img"] = I_PEPP
    meta_list.append(m2)
    m3 = dict(key="cardamom", id="CARDAMOM", name="Cardamom")
    m3["badge"] = "🏆 8mm+ Bold Export Grade"
    m3["tag"] = "Western Ghats Green Pods"
    m3["desc"] = "Bold green pods bursting with sweet oils."
    m3["img"] = I_CARD
    meta_list.append(m3)
    m4 = dict(key="cinnamon", id="CINNAMON", name="Cinnamon")
    m4["badge"] = "🌿 Pure Aromatic Bark"
    m4["tag"] = "Sweet & Fragrant Quills"
    m4["desc"] = "Hand-rolled quills with sweet-spicy aroma."
    m4["img"] = I_CINN
    meta_list.append(m4)
    m5 = dict(key="clove", id="CLOVE", name="Hand-Picked Whole Cloves")
    m5["badge"] = "✨ Oil-Rich Whole Buds"
    m5["tag"] = "Hand-Sorted Whole Laung"
    m5["desc"] = "Plump whole clove buds rich in natural oil."
    m5["img"] = I_CLOV
    meta_list.append(m5)
    items = []
    for m in meta_list:
        pkey = m["key"]
        in_stk = False
        for tk, tv in t1_stock.items():
            if pkey in tk or tk in pkey:
                in_stk = tv
                break
        if not in_stk:
            continue
        matched_t2 = []
        for r2 in t2_rows:
            r2n = r2["name"].lower()
            if pkey in r2n or (pkey == "clove" and "clove" in r2n):
                matched_t2.append(r2)
        opts = []
        idx_o = 1
        for r2 in matched_t2:
            oid = m["id"] + "_" + str(idx_o)
            idx_o = idx_o + 1
            raw_nm = " ".join(r2["name"].split())
            wt_i = r2["wt"]
            pr_f = r2["price"]
            if pkey == "coffee":
                lbl = raw_nm
            elif len(matched_t2) > 1:
                lbl = str(wt_i) + "g Pack"
            else:
                lbl = raw_nm
            opts.append(mk_opt(oid, lbl, wt_i, pr_f))
        if not opts:
            def_wt = int(to_num(t1_pkg.get(pkey, "100"), 100))
            oid = m["id"] + "_1"
            opts.append(mk_opt(oid, m["name"], def_wt, 200.0))
        c_item = dict()
        c_item["id"] = m["id"]
        c_item["name"] = m["name"]
        c_item["badge"] = m["badge"]
        c_item["tag"] = m["tag"]
        c_item["desc"] = m["desc"]
        c_item["img"] = m["img"]
        c_item["has_selector"] = (pkey == "coffee" or len(opts) > 1)
        if pkey == "coffee":
            c_item["sel_title"] = "Select Blend"
        else:
            c_item["sel_title"] = "Select Pack Size"
        c_item["options"] = opts
        items.append(c_item)
    return items


def build_sku_map(catalog):
    sku_map = dict()
    for p in catalog:
        for opt in p["options"]:
            s = dict()
            s["id"] = opt["id"]
            if p["has_selector"]:
                if p["id"] == "COFFEE":
                    s["name"] = p["name"] + " (" + opt["label"] + ")"
                else:
                    s["name"] = p["name"]
            else:
                s["name"] = p["name"]
            s["weight"] = opt["weight"]
            s["price"] = opt["price"]
            sku_map[opt["id"]] = s
    return sku_map


def save_order_to_gsheet(orec):
    w_url = _sec("GSHEET_WEBHOOK_URL", "")
    if not w_url:
        return (False, "NO_URL_IN_SECRETS")
    pld = dict()
    pld["action"] = "save"
    pld["order_id"] = orec["order_id"]
    pld["date"] = orec["date"]
    pld["phone"] = orec["phone"]
    pld["customer_name"] = orec.get("customer_name", "")
    pld["address"] = orec.get("address", "")
    pld["pin_code"] = orec.get("pin_code", "")
    pld["items_summary"] = " | ".join(orec["items_lines"])
    pld["product_subtotal"] = orec["product_subtotal"]
    pld["shipping_cost"] = orec["shipping_cost"]
    pld["grand_total"] = orec["grand_total"]
    pld["cart_json"] = json.dumps(orec["cart_snapshot"])
    pld["placed_by"] = orec.get("placed_by", "Customer")
    try:
        r = requests.get(w_url, params=pld, timeout=15)
        ok = r.status_code == 200 and "SAVED_OK" in r.text
        return (ok, r.text)
    except Exception as e:
        return (False, str(e))


def parse_gsheet_row(row):
    rec = dict()
    rec["order_id"] = str(row.get("order_id", ""))
    rec["date"] = str(row.get("date", ""))
    rec["phone"] = str(row.get("phone", "")).strip()
    rec["customer_name"] = str(row.get("customer_name", ""))
    rec["address"] = str(row.get("address", ""))
    rec["pin_code"] = str(row.get("pin_code", ""))
    isum = str(row.get("items_summary", ""))
    rec["items_lines"] = isum.split(" | ") if isum else []
    psub = row.get("product_subtotal", 0.0)
    rec["product_subtotal"] = float(psub)
    sh_c = row.get("shipping_cost", 0.0)
    rec["shipping_cost"] = float(sh_c)
    gtot = row.get("grand_total", 0.0)
    rec["grand_total"] = float(gtot)
    c_js = str(row.get("cart_json", ""))
    try:
        rec["cart_snapshot"] = json.loads(c_js)
    except Exception:
        rec["cart_snapshot"] = dict()
    p_by = str(row.get("placed_by", "")).strip()
    rec["placed_by"] = p_by if p_by else "Customer"
    return rec


def load_all_orders_from_gsheet():
    w_url = _sec("GSHEET_WEBHOOK_URL", "")
    if not w_url:
        return []
    try:
        r = requests.get(w_url, timeout=15)
        if r.status_code != 200:
            return []
        rows = r.json()
        out = []
        for row in rows:
            if row.get("order_id"):
                out.append(parse_gsheet_row(row))
        return out
    except Exception:
        return []


def load_orders_from_gsheet(phone_str):
    all_o = load_all_orders_from_gsheet()
    out = []
    target_ph = str(phone_str).strip()
    for rec in all_o:
        if rec["phone"] == target_ph:
            out.append(rec)
    return out


def _get_sms_gate_creds():
    u_keys = [
        "SMS_GATE_USER",
        "SMS_GATE_USERNAME",
        "SMSGATE_USER",
        "SMSGATE_USERNAME",
        "SMS_USER",
        "SMS_USERNAME",
    ]
    p_keys = [
        "SMS_GATE_PASS",
        "SMS_GATE_PASSWORD",
        "SMSGATE_PASS",
        "SMSGATE_PASSWORD",
        "SMS_PASS",
        "SMS_PASSWORD",
    ]
    sg_u = ""
    sg_p = ""
    for k in u_keys:
        v = _sec(k, "")
        if v:
            sg_u = v
            break
    for k in p_keys:
        v = _sec(k, "")
        if v:
            sg_p = v
            break
    return sg_u, sg_p


def send_customer_sms(recipient, text_body):
    dgts = "".join(ch for ch in str(recipient) if ch.isdigit())
    if len(dgts) == 10:
        dgts = "91" + dgts
    phone_e164 = "+" + dgts
    clean_sms = str(text_body)

    sg_u, sg_p = _get_sms_gate_creds()
    sg_url = _sec(
        "SMS_GATE_URL",
        "https://api.sms-gate.app/3rdparty/v1/message",
    )
    if not sg_url:
        sg_url = "https://api.sms-gate.app/3rdparty/v1/message"

    sim_slot = _sec("SMS_SIM_NUMBER", "")
    last_err = "NO_SMS_GATE_CREDENTIALS_IN_SECRETS"

    if sg_u and sg_p:
        pld = dict(message=clean_sms, phoneNumbers=[phone_e164])
        if sim_slot and sim_slot.isdigit():
            pld["simNumber"] = int(sim_slot)
        for attempt in range(2):
            try:
                r = requests.post(
                    sg_url,
                    json=pld,
                    auth=(sg_u, sg_p),
                    timeout=15,
                )
                if r.status_code in [200, 201, 202]:
                    return (True, "SMS_GATE_OK")
                last_err = "HTTP_" + str(r.status_code) + ":" + r.text
            except Exception as e:
                last_err = str(e)
            if attempt == 0:
                time.sleep(0.5)

    tb_key = _sec("TEXTBEE_API_KEY", "")
    tb_dev = _sec("TEXTBEE_DEVICE_ID", "")
    if tb_key and tb_dev:
        tb_url = (
            "https://api.textbee.dev/api/v1/gateway/devices/"
            + str(tb_dev)
            + "/send-sms"
        )
        hdr = {"x-api-key": tb_key, "Content-Type": "application/json"}
        pld = dict(recipients=[phone_e164], message=clean_sms)
        try:
            r = requests.post(tb_url, json=pld, headers=hdr, timeout=12)
            if r.status_code in [200, 201, 202]:
                return (True, "TEXTBEE_OK")
            last_err = "TB_" + str(r.status_code) + ":" + r.text
        except Exception as e:
            last_err = str(e)

    return (False, last_err)


def send_owner_whatsapp(recipient, text_body):
    g_id = _sec("GREEN_ID_INSTANCE", "710722871626")
    if not g_id:
        g_id = "710722871626"
    g_tk = _sec("GREEN_API_TOKEN", "")
    u = _sec("WHATSAPP_API_URL", "")
    t = _sec("WHATSAPP_API_TOKEN", "")
    if not g_tk and t and (not u or "greenapi.com" in u):
        g_tk = t
    chat_id = str(recipient).strip()
    if "@" not in chat_id:
        chat_id = chat_id + "@c.us"
    if g_tk:
        g_base = "https://7107.api.greenapi.com/waInstance"
        g_url = g_base + str(g_id) + "/sendMessage/" + str(g_tk)
        pld = dict(chatId=chat_id, message=text_body)
        last_err = ""
        for attempt in range(2):
            try:
                r = requests.post(g_url, json=pld, timeout=10)
                if r.status_code in [200, 201] and "idMessage" in r.text:
                    return (True, r.text)
                last_err = r.text
            except Exception as e:
                last_err = str(e)
            if attempt == 0:
                time.sleep(0.5)
        return (False, last_err)
    if u and "greenapi.com" in u:
        pld = dict(chatId=chat_id, message=text_body)
        last_err = ""
        for attempt in range(2):
            try:
                r = requests.post(u, json=pld, timeout=10)
                if r.status_code in [200, 201] and "idMessage" in r.text:
                    return (True, r.text)
                last_err = r.text
            except Exception as e:
                last_err = str(e)
            if attempt == 0:
                time.sleep(0.5)
        return (False, last_err)
    return (False, "NO_GREEN_API_CREDENTIALS")


def send_whatsapp_text(recipient, text_body, is_owner=None):
    raw_rec = str(recipient).strip()
    dg = "918618628460@c.us"
    grp = _sec("OWNER_WHATSAPP_GROUP_ID", dg) or dg
    if is_owner is None:
        is_owner = (
            raw_rec == grp
            or raw_rec == dg
            or raw_rec.endswith("@g.us")
            or raw_rec.endswith("@c.us")
        )
    if is_owner:
        return send_owner_whatsapp(raw_rec, text_body)
    return send_customer_sms(raw_rec, text_body)


def dispatch_order(info):
    oid = info["oid"]
    cn = info["cname"]
    cp_num = info["cphone"]
    ca = info["caddr"]
    cpin = info["cpin"]
    lines = info["lines"]
    sub = info["sub"]
    tot = info["tot"]
    is_adm = info.get("is_admin", False)
    p_by = info.get("placed_by", "Customer")
    d_mode = info.get("deliv_mode", "Post / Courier")
    NL = chr(10)
    SEP = "--------------------------------"
    SMS_EQ = "======================"
    SMS_LN = "----------------------"
    ts = now_ist().strftime("%d %b %Y, %I:%M %p IST")
    one_addr = " ".join(str(ca).splitlines()).strip()
    is_post = ("post" in d_mode.lower()) or ("ship" in d_mode.lower())
    if not is_post:
        full_addr = d_mode
    else:
        full_addr = one_addr + " - PIN: " + str(cpin)
    inv_items = []
    idx_n = 1
    for l in lines:
        inv_items.append(str(idx_n) + ". " + l)
        idx_n = idx_n + 1
    items_block = NL.join(inv_items)
    tot_s = "Rs. " + str(int(round(tot)))

    cp = []
    cp.append("PAKADARPANA")
    cp.append("Chikmagalur Estate Coffee & Spices")
    cp.append(SMS_EQ)
    cp.append("ORDER INVOICE")
    cp.append("Invoice No : #" + str(oid))
    cp.append("Date       : " + str(ts))
    cp.append("Customer   : " + str(cn))
    cp.append("Mobile     : +" + str(cp_num))
    cp.append("Mode       : " + str(d_mode))
    cp.append(SMS_LN)
    cp.append("ITEMS ORDERED:")
    cp.append(items_block)
    cp.append(SMS_LN)
    cp.append("PRODUCT TOTAL : " + tot_s)
    if is_post:
        cp.append(
            "(Note: Nominal shipment charge will be extra and notified "
            "after booking via India Post.)"
        )
    cp.append(SMS_LN)
    cp.append("DELIVERY DETAILS:")
    cp.append(full_addr)
    cp.append(SMS_EQ)
    cp.append("Thank you for shopping with Pakadarpana!")
    cp.append("Help: 8618628460 / 9019687566")
    cust_msg = NL.join(cp)

    dg = "918618628460@c.us"
    grp = _sec("OWNER_WHATSAPP_GROUP_ID", dg)
    if not grp:
        grp = dg
    op = []
    op.append("*PAKADARPANA - NEW ORDER DISPATCH*")
    op.append(SEP)
    op.append("Order ID   : #" + str(oid))
    op.append("Date       : " + str(ts))
    op.append("Placed By  : " + str(p_by))
    op.append("Mode       : " + str(d_mode))
    op.append("Customer   : " + str(cn))
    op.append("Mobile     : +" + str(cp_num))
    op.append(SEP)
    op.append("*ORDER ITEMS*")
    op.append(items_block)
    op.append(SEP)
    op.append("*PRODUCT TOTAL : " + tot_s + "*")
    if is_post:
        op.append(
            "_Note: Nominal shipment charge extra (to be notified after "
            "India Post booking)._"
        )
    op.append(SEP)
    op.append("*SHIP / DELIVER TO*")
    op.append(full_addr)
    owner_msg = NL.join(op)

    if is_adm:
        ok2, _ = send_owner_whatsapp(grp, owner_msg)
        return True, ok2, cust_msg, owner_msg
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(send_customer_sms, cp_num, cust_msg)
        f2 = ex.submit(send_owner_whatsapp, grp, owner_msg)
        ok1, _ = f1.result()
        ok2, _ = f2.result()
    return ok1, ok2, cust_msg, owner_msg


if "cart" not in SS:
    SS.cart = dict()
if "active_tab" not in SS:
    SS.active_tab = "🛍️ Products"
if "auth_verified" not in SS:
    SS.auth_verified = False
if "verified_phone" not in SS:
    SS.verified_phone = ""
if "customer_name" not in SS:
    SS.customer_name = ""
if "generated_pin" not in SS:
    SS.generated_pin = None
if "pending_phone" not in SS:
    SS.pending_phone = ""
if "order_history" not in SS:
    SS.order_history = []
if "saved_addr" not in SS:
    SS.saved_addr = ""
if "saved_pin" not in SS:
    SS.saved_pin = ""
if "last_confirmed_id" not in SS:
    SS.last_confirmed_id = ""
if "show_balloons" not in SS:
    SS.show_balloons = False
if "admin_user" not in SS:
    SS.admin_user = ""
if "adm_step_confirmed" not in SS:
    SS.adm_step_confirmed = False
if "adm_deliv_mode" not in SS:
    SS.adm_deliv_mode = "Pickup / Delivery"
if "adm_cust_name" not in SS:
    SS.adm_cust_name = ""
if "adm_cust_phone" not in SS:
    SS.adm_cust_phone = ""
if "adm_cust_addr" not in SS:
    SS.adm_cust_addr = ""
if "adm_cust_pin" not in SS:
    SS.adm_cust_pin = ""
if "prev_sel" not in SS:
    SS.prev_sel = dict()
if "gal_idx" not in SS:
    SS.gal_idx = 0
if "cust_deliv_mode" not in SS:
    SS.cust_deliv_mode = "Post / Courier"
if "cust_step_confirmed" not in SS:
    SS.cust_step_confirmed = False

PRODUCTS = get_catalog()
SKU_MAP = build_sku_map(PRODUCTS)

render_brand_header(SS.admin_user)

TABS = ["🛍️ Products", "📦 Orders", "🔄 History", "🌿 About Us"]
if SS.active_tab not in TABS:
    SS.active_tab = "🛍️ Products"
c_i = TABS.index(SS.active_tab)
sel_t = st.radio(
    "Navigation",
    TABS,
    index=c_i,
    horizontal=True,
    label_visibility="collapsed",
)
if sel_t != SS.active_tab:
    SS.active_tab = sel_t
    st.rerun()

st.markdown(
    "<div style='border-top:1px solid #e0d6cc;margin:2px 0 4px 0;'></div>",
    unsafe_allow_html=True,
)

if SS.active_tab == "🛍️ Products":
    st.image(I_HERO, use_container_width=True)
    st.subheader("✨ Select Your Fresh Harvest")
    st.caption("Showing live in-stock harvest & pricing from our estate catalog.")
    for prod in PRODUCTS:
        with st.container(border=True):
            st.caption(prod["badge"])
            cols_p = list(st.columns(2))
            col_left = cols_p.pop(0)
            col_right = cols_p.pop(0)
            with col_left:
                st.image(prod["img"], use_container_width=True)
            with col_right:
                st.markdown("#### " + prod["name"])
                st.caption(prod["tag"])
                st.write(prod["desc"])
                opts = prod["options"]
                if prod["has_selector"]:
                    lbls = [o["label"] for o in opts]
                    rk = "sel_" + prod["id"]
                    s_l = st.radio(prod["sel_title"], lbls, key=rk)
                    prev_l = SS.prev_sel.get(prod["id"], s_l)
                    if prev_l != s_l:
                        for o in opts:
                            oid_clr = o["id"]
                            if oid_clr in SS.cart:
                                del SS.cart[oid_clr]
                            SS["qty_" + oid_clr] = 0
                        SS.prev_sel[prod["id"]] = s_l
                    else:
                        SS.prev_sel[prod["id"]] = s_l
                    s_opt = None
                    for o in opts:
                        if s_opt is None or o["label"] == s_l:
                            s_opt = o
                    for o in opts:
                        if o["id"] != s_opt["id"]:
                            oid_other = o["id"]
                            if oid_other in SS.cart:
                                del SS.cart[oid_other]
                            SS["qty_" + oid_other] = 0
                else:
                    s_opt = None
                    for o in opts:
                        if s_opt is None:
                            s_opt = o
                sid = s_opt["id"]
                cq = int(SS.cart.get(sid, 0))
                ps = str(int(s_opt["price"]))
                ws = s_opt["weight"]
                pr_line = "**Rs." + ps + "** / " + ws
                st.markdown(pr_line)
                if prod["has_selector"]:
                    ql = "Qty (" + s_opt["label"] + ")"
                else:
                    ql = "Qty (" + ws + ")"
                qk = "qty_" + sid
                qv = st.number_input(ql, 0, 50, cq, key=qk)
                if qv > 0:
                    SS.cart[sid] = qv
                elif sid in SS.cart:
                    del SS.cart[sid]
    tot_i = 0
    r_sub = 0.0
    for i, q in list(SS.cart.items()):
        if i in SKU_MAP:
            tot_i = tot_i + q
            r_sub = r_sub + (SKU_MAP[i]["price"] * q)
        else:
            del SS.cart[i]
    st.divider()
    if tot_i > 0:
        SS.last_confirmed_id = ""
        bm1 = "🛒 " + str(tot_i) + " pack(s) • **Total: Rs." + str(int(r_sub)) + "**"
        st.success(bm1)
        if st.button("Proceed to Checkout ➡️", type="primary"):
            SS.adm_step_confirmed = False
            SS.cust_step_confirmed = False
            SS.active_tab = "📦 Orders"
            st.rerun()
    else:
        st.info("👆 Select at least 1 product above.")

elif SS.active_tab == "📦 Orders":
    if SS.admin_user:
        adm_id = SS.admin_user
        st.subheader("🛡️ Admin Order Desk — " + adm_id)
        if not SS.cart:
            if SS.last_confirmed_id:
                if SS.show_balloons:
                    st.balloons()
                    SS.show_balloons = False
                oid = SS.last_confirmed_id
                st.button("✅ Order Placed", disabled=True)
                msg_ok = "🎉 Admin Order #" + oid + " Confirmed! Sent to Admin WhatsApp Group."
                st.success(msg_ok)
                n_c = list(st.columns(2))
                nc_left = n_c.pop(0)
                nc_right = n_c.pop(0)
                if nc_left.button("🛍️ Start New Admin Order"):
                    SS.last_confirmed_id = ""
                    SS.adm_step_confirmed = False
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
                if nc_right.button("🔄 View Admin History"):
                    SS.active_tab = "🔄 History"
                    st.rerun()
            else:
                st.warning("Your cart is currently empty.")
                if st.button("⬅️ Browse Products"):
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
        elif not SS.adm_step_confirmed:
            with st.container(border=True):
                st.markdown("**Step 1: Fulfillment Mode & Customer Details**")
                m_opts = ["Pickup / Delivery", "Shipment"]
                m_idx = 0 if SS.adm_deliv_mode == "Pickup / Delivery" else 1
                sel_m = st.radio(
                    "Select Fulfillment Mode *",
                    m_opts,
                    index=m_idx,
                    horizontal=True,
                )
                SS.adm_deliv_mode = sel_m
                if sel_m == "Shipment":
                    st.info("📦 Note: Shipment charge will be additional.")
                c_cols = list(st.columns(2))
                cc_left = c_cols.pop(0)
                cc_right = c_cols.pop(0)
                with cc_left:
                    in_cn = st.text_input(
                        "Customer Full Name *",
                        value=SS.adm_cust_name,
                    )
                with cc_right:
                    in_cp = st.text_input(
                        "Customer 10-Digit Mobile *",
                        value=SS.adm_cust_phone,
                    )
                in_ca = SS.adm_cust_addr
                in_pin = SS.adm_cust_pin
                if sel_m == "Shipment":
                    ad_cols = list(st.columns(2))
                    adl = ad_cols.pop(0)
                    adr = ad_cols.pop(0)
                    with adl:
                        in_ca = st.text_input(
                            "Street Address (House, Street, Area, City) *",
                            value=SS.adm_cust_addr,
                        )
                    with adr:
                        in_pin = st.text_input(
                            "PIN Code (6-Digit) *",
                            value=SS.adm_cust_pin,
                            max_chars=6,
                        )
                b_cols = list(st.columns(2))
                bl = b_cols.pop(0)
                br = b_cols.pop(0)
                if bl.button("⬅️ Edit Items"):
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
                if br.button("Confirm Details & View Summary ➡️", type="primary"):
                    dgts = "".join(filter(str.isdigit, in_cp))
                    if len(dgts) == 10:
                        dgts = "91" + dgts
                    if not in_cn.strip() or len(dgts) < 12:
                        st.error("Enter valid Customer Name and 10-digit Mobile.")
                    elif sel_m == "Shipment" and len(in_ca.strip()) < 5:
                        st.error("Street Address is mandatory for Shipment.")
                    elif sel_m == "Shipment" and (
                        not in_pin.strip().isdigit() or len(in_pin.strip()) != 6
                    ):
                        st.error("6-Digit PIN Code is mandatory for Shipment.")
                    else:
                        SS.adm_cust_name = in_cn.strip()
                        SS.adm_cust_phone = dgts
                        if sel_m == "Shipment":
                            SS.adm_cust_addr = in_ca.strip()
                            SS.adm_cust_pin = in_pin.strip()
                        else:
                            SS.adm_cust_addr = "Pickup / Direct Delivery"
                            SS.adm_cust_pin = "000000"
                        SS.adm_step_confirmed = True
                        st.rerun()
        else:
            d_mode = SS.adm_deliv_mode
            v_n = SS.adm_cust_name
            v_p = SS.adm_cust_phone
            c_addr = SS.adm_cust_addr
            c_pin = SS.adm_cust_pin
            p_sub = 0.0
            sh_c = 0.0
            i_lines = []
            tbl_rows = []
            tbl_rows.append("| Item | Qty | Price | Total |")
            tbl_rows.append("|:---|:---|:---|:---|")
            for pid, qty in SS.cart.items():
                if pid in SKU_MAP:
                    pr = SKU_MAP[pid]
                    lc = pr["price"] * qty
                    p_sub = p_sub + lc
                    up = str(int(pr["price"]))
                    lcs = str(int(round(lc)))
                    lp1 = pr["name"] + " (" + pr["weight"] + ")"
                    lp2 = " x " + str(qty) + " = Rs." + lcs
                    i_lines.append(lp1 + lp2)
                    c1_s = "| " + lp1 + " | " + str(qty)
                    c2_s = " | Rs." + up + " | **Rs." + lcs + "** |"
                    tbl_rows.append(c1_s + c2_s)
            g_tot = p_sub
            gts = str(int(round(g_tot)))
            tbl_rows.append("| **GRAND TOTAL** | | | **Rs." + gts + "** |")
            with st.container(border=True):
                st.markdown("**📦 Order Summary (Admin: " + adm_id + ")**")
                info_line = "👤 **Customer:** " + v_n + " (+" + v_p + ") • **Mode:** " + d_mode
                st.caption(info_line)
                if d_mode == "Shipment":
                    st.caption("📍 **Ship To:** " + c_addr + " - PIN: " + c_pin)
                st.markdown(chr(10).join(tbl_rows))
                if d_mode == "Shipment":
                    st.info(
                        "📮 **Note:** Nominal shipment charge will be extra "
                        "and will be notified after it is booked via India Post."
                    )
                a_c = list(st.columns(2))
                ac_left = a_c.pop(0)
                ac_right = a_c.pop(0)
                if ac_left.button("⬅️ Edit Customer Details"):
                    SS.adm_step_confirmed = False
                    st.rerun()
                if ac_right.button("✅ Place Admin Order", type="primary"):
                    oid = now_ist().strftime("PKD%m%d%H%M%S")
                    p_by_tag = "Admin (" + adm_id + ")"
                    inf = dict(oid=oid, cname=v_n, cphone=v_p)
                    inf["caddr"] = c_addr
                    inf["cpin"] = c_pin
                    inf["lines"] = i_lines
                    inf["sub"] = p_sub
                    inf["ship"] = 0.0
                    inf["tot"] = g_tot
                    inf["is_admin"] = True
                    inf["placed_by"] = p_by_tag
                    inf["deliv_mode"] = d_mode
                    with st.spinner("Dispatching to Admin WhatsApp Group..."):
                        res = dispatch_order(inf)
                        ok_c, ok_o, c_pr, o_pr = res
                        rdt = now_ist().strftime("%d-%b-%Y %I:%M %p IST")
                        snp = SS.cart.copy()
                        orec = dict(order_id=oid, date=rdt, phone=v_p)
                        orec["customer_name"] = v_n
                        orec["address"] = c_addr
                        orec["pin_code"] = c_pin
                        orec["cart_snapshot"] = snp
                        orec["items_lines"] = i_lines
                        orec["product_subtotal"] = p_sub
                        orec["shipping_cost"] = 0.0
                        orec["grand_total"] = g_tot
                        orec["placed_by"] = p_by_tag
                        SS.order_history.append(orec)
                        save_order_to_gsheet(orec)
                    SS.cart = dict()
                    SS.adm_cust_name = ""
                    SS.adm_cust_phone = ""
                    SS.adm_cust_addr = ""
                    SS.adm_cust_pin = ""
                    for pid in SKU_MAP:
                        SS["qty_" + pid] = 0
                    SS.last_confirmed_id = oid
                    SS.adm_step_confirmed = False
                    SS.show_balloons = True
                    st.rerun()
    elif not SS.auth_verified:
        st.subheader("🔐 Verify Your Mobile Number")
        st.write("Verify your mobile number with a 4-digit PIN sent via SMS.")
        with st.container(border=True):
            cnm = SS.customer_name
            name_in = st.text_input("Your Full Name *", value=cnm)
            pph = SS.pending_phone
            phone_in = st.text_input("10-Digit Mobile *", value=pph)
            if st.button("📲 Send 4-Digit PIN via SMS"):
                dgts = "".join(filter(str.isdigit, phone_in))
                if len(dgts) == 10:
                    dgts = "91" + dgts
                if not name_in.strip() or len(dgts) < 12:
                    st.error("Enter name and 10-digit number.")
                else:
                    pc = str(random.randint(1000, 9999))
                    SS.pending_phone = dgts
                    SS.customer_name = name_in.strip()
                    om = (
                        "PAKADARPANA\n"
                        "----------------------\n"
                        "Verification PIN: " + pc + "\n"
                        "----------------------\n"
                        "Enter this 4-digit PIN on the portal to proceed."
                    )
                    with st.spinner("Sending 4-Digit PIN via SMS..."):
                        ok, mode = send_customer_sms(dgts, om)
                    if ok:
                        SS.generated_pin = pc
                        st.success(
                            "✅ 4-Digit PIN sent via SMS to +"
                            + dgts
                            + ". Please check your SMS messages and enter it below."
                        )
                    else:
                        SS.generated_pin = None
                        st.error(
                            "⚠️ Unable to send PIN via SMS right now ("
                            + str(mode)[:60]
                            + "). Please check your 10-digit mobile number "
                            "and click 'Send 4-Digit PIN via SMS' again, or contact "
                            "8618628460 / 9019687566 for help."
                        )
            if SS.generated_pin:
                st.divider()
                ep = st.text_input("Enter 4-Digit PIN", max_chars=4)
                if st.button("🔓 Verify PIN & View Order"):
                    if ep.strip() == SS.generated_pin:
                        SS.auth_verified = True
                        SS.verified_phone = SS.pending_phone
                        cloud_o = load_orders_from_gsheet(SS.verified_phone)
                        if cloud_o:
                            existing_ids = [x["order_id"] for x in SS.order_history]
                            for co in cloud_o:
                                if co["order_id"] not in existing_ids:
                                    SS.order_history.append(co)
                        st.rerun()
                    else:
                        st.error("Incorrect 4-digit PIN.")
    else:
        v_n = SS.customer_name
        v_p = SS.verified_phone
        t_c = list(st.columns(2))
        tc_left = t_c.pop(0)
        tc_right = t_c.pop(0)
        tc_left.markdown("✅ **Customer:** " + v_n)
        if tc_right.button("Change Phone"):
            SS.auth_verified = False
            SS.generated_pin = None
            st.rerun()
        if not SS.cart:
            if SS.last_confirmed_id:
                if SS.show_balloons:
                    st.balloons()
                    SS.show_balloons = False
                oid = SS.last_confirmed_id
                st.button("✅ Order Placed", disabled=True)
                st.success("🎉 Order #" + oid + " Confirmed! Invoice sent via SMS.")
                n_c = list(st.columns(2))
                nc_left = n_c.pop(0)
                nc_right = n_c.pop(0)
                if nc_left.button("🛍️ Start New Order"):
                    SS.last_confirmed_id = ""
                    SS.cust_step_confirmed = False
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
                if nc_right.button("🔄 View Past Orders"):
                    SS.active_tab = "🔄 History"
                    st.rerun()
            else:
                st.warning("Your cart is currently empty.")
                if st.button("⬅️ Browse Products"):
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
        elif not SS.cust_step_confirmed:
            with st.container(border=True):
                st.markdown("**Step 1: Select Delivery Mode & Address Details**")
                c_modes = ["Post / Courier", "Self Pickup"]
                cm_idx = 0 if SS.cust_deliv_mode == "Post / Courier" else 1
                sel_cm = st.radio(
                    "Select Delivery Mode *",
                    c_modes,
                    index=cm_idx,
                    horizontal=True,
                )
                SS.cust_deliv_mode = sel_cm
                d_addr = SS.saved_addr
                d_pin = SS.saved_pin
                if sel_cm == "Post / Courier":
                    st.info("📦 Note: Shipment charge will be additional.")
                    addr_cols = list(st.columns(2))
                    ad_left = addr_cols.pop(0)
                    ad_right = addr_cols.pop(0)
                    with ad_left:
                        d_addr = st.text_input(
                            "Street Address (House, Street, Area, City) *",
                            value=SS.saved_addr,
                        )
                    with ad_right:
                        d_pin = st.text_input(
                            "PIN Code (6-Digit) *",
                            value=SS.saved_pin,
                            max_chars=6,
                        )
                else:
                    st.info(
                        "🏡 Self Pickup selected — click below to review "
                        "your Order Summary before placing the order."
                    )
                b_c = list(st.columns(2))
                b_l = b_c.pop(0)
                b_r = b_c.pop(0)
                if b_l.button("⬅️ Edit Items"):
                    SS.active_tab = "🛍️ Products"
                    st.rerun()
                if b_r.button(
                    "Confirm Delivery & View Order Summary ➡️",
                    type="primary",
                ):
                    clean_addr = d_addr.strip()
                    clean_pin = d_pin.strip()
                    if sel_cm == "Post / Courier" and (
                        not clean_addr or len(clean_addr) < 5
                    ):
                        st.error("Street Address is mandatory (min 5 chars).")
                    elif sel_cm == "Post / Courier" and (
                        not clean_pin.isdigit() or len(clean_pin) != 6
                    ):
                        st.error("6-Digit numerical PIN Code is mandatory.")
                    else:
                        if sel_cm == "Post / Courier":
                            SS.saved_addr = clean_addr
                            SS.saved_pin = clean_pin
                        else:
                            SS.saved_addr = "Self Pickup"
                            SS.saved_pin = "000000"
                        SS.cust_step_confirmed = True
                        st.rerun()
        else:
            sel_cm = SS.cust_deliv_mode
            clean_addr = SS.saved_addr
            clean_pin = SS.saved_pin
            p_sub = 0.0
            i_lines = []
            tbl_rows = []
            tbl_rows.append("| Item | Qty | Price | Total |")
            tbl_rows.append("|:---|:---|:---|:---|")
            for pid, qty in SS.cart.items():
                if pid in SKU_MAP:
                    pr = SKU_MAP[pid]
                    lc = pr["price"] * qty
                    p_sub = p_sub + lc
                    up = str(int(pr["price"]))
                    lcs = str(int(round(lc)))
                    lp1 = pr["name"] + " (" + pr["weight"] + ")"
                    lp2 = " x " + str(qty) + " = Rs." + lcs
                    i_lines.append(lp1 + lp2)
                    c1_s = "| " + lp1 + " | " + str(qty)
                    c2_s = " | Rs." + up + " | **Rs." + lcs + "** |"
                    tbl_rows.append(c1_s + c2_s)
            g_tot = p_sub
            gts = str(int(round(g_tot)))
            tbl_rows.append("| **GRAND TOTAL** | | | **Rs." + gts + "** |")
            with st.container(border=True):
                st.markdown("**📦 Order Summary**")
                st.caption(
                    "👤 **Customer:** " + v_n + " (+" + v_p + ") • "
                    "**Delivery Mode:** " + sel_cm
                )
                if sel_cm == "Post / Courier":
                    st.caption(
                        "📍 **Delivery Address:** " + clean_addr + " - PIN: " + clean_pin
                    )
                st.markdown(chr(10).join(tbl_rows))
                if sel_cm == "Post / Courier":
                    st.info(
                        "📮 **Note:** Nominal shipment charge will be extra "
                        "and will be notified after it is booked via India Post."
                    )
                a_c = list(st.columns(2))
                ac_left = a_c.pop(0)
                ac_right = a_c.pop(0)
                if ac_left.button("⬅️ Edit Delivery Mode / Address"):
                    SS.cust_step_confirmed = False
                    st.rerun()
                if ac_right.button("✅ Place Order", type="primary"):
                    oid = now_ist().strftime("PKD%m%d%H%M%S")
                    inf = dict(oid=oid, cname=v_n, cphone=v_p)
                    inf["caddr"] = clean_addr
                    inf["cpin"] = clean_pin
                    inf["lines"] = i_lines
                    inf["sub"] = p_sub
                    inf["ship"] = 0.0
                    inf["tot"] = g_tot
                    inf["is_admin"] = False
                    inf["placed_by"] = "Customer"
                    inf["deliv_mode"] = sel_cm
                    with st.spinner("Generating Invoice & Sending SMS..."):
                        res = dispatch_order(inf)
                        ok_c, ok_o, c_pr, o_pr = res
                        rdt = now_ist().strftime("%d-%b-%Y %I:%M %p IST")
                        snp = SS.cart.copy()
                        orec = dict(order_id=oid, date=rdt, phone=v_p)
                        orec["customer_name"] = v_n
                        orec["address"] = clean_addr
                        orec["pin_code"] = clean_pin
                        orec["cart_snapshot"] = snp
                        orec["items_lines"] = i_lines
                        orec["product_subtotal"] = p_sub
                        orec["shipping_cost"] = 0.0
                        orec["grand_total"] = g_tot
                        orec["placed_by"] = "Customer"
                        SS.order_history.append(orec)
                        save_order_to_gsheet(orec)
                    SS.cart = dict()
                    SS.saved_addr = ""
                    SS.saved_pin = ""
                    for pid in SKU_MAP:
                        SS["qty_" + pid] = 0
                    SS.last_confirmed_id = oid
                    SS.cust_step_confirmed = False
                    SS.show_balloons = True
                    st.rerun()

elif SS.active_tab == "🌿 About Us":
    st.subheader("🌿 From Our Chikmagalur Estate to Your Kitchen")
    st.caption(
        "A story of passion, scientific cultivation, and uncompromised purity "
        "in the heart of the Western Ghats."
    )
    with st.container(border=True):
        top_ab = list(st.columns(2))
        tab_l = top_ab.pop(0)
        tab_r = top_ab.pop(0)
        with tab_l:
            st.markdown("#### 🌱 The Pakadarpana Revival Story")
            s1 = (
                "**Pakadarpana** was born when two agricultural enthusiasts "
                "acquired a heritage plantation in Chikmagalur to revive "
                "traditional **Coffee, Black Pepper, and Cardamom** through "
                "**sustainable farming and scientific agronomy**."
            )
            s2 = (
                "Supported wholeheartedly by their spouses and families, "
                "every product on this portal is **100% grown, hand-picked, "
                "sun-dried, and packaged by us on our own estate**."
            )
            st.write(s1)
            st.write(s2)
        with tab_r:
            st.image(I_HERO, width=280)
            st.markdown(
                "> **Our Guiding Promise:** *What goes into our own family "
                "kitchen is the exact same harvest delivered to your kitchen "
                "— pure and farm-fresh.*"
            )
    with st.container(border=True):
        st.markdown("#### 🏆 Our Signature Estate Harvests & Nature Stay")
        h_cols = list(st.columns(3))
        hc1 = h_cols.pop(0)
        hc2 = h_cols.pop(0)
        hc3 = h_cols.pop(0)
        with hc1:
            st.image(I_COFF, width=130)
            st.markdown("**☕ Chikmagalur Coffee**")
            st.caption(
                "**Arabica** for rich flavor & **Robusta** for bold taste. "
                "Available in **100% Pure**, **90/10**, or **80/20 Chicory** "
                "blends. Rare **Kopi Luwak (Civet Coffee)** prepared on "
                "special orders."
            )
        with hc2:
            st.image(I_CARD, width=130)
            st.markdown("**🏆 Heirloom Cardamom**")
            st.caption(
                "Indigenous Western Ghats variety grown for 100s of years. "
                "Naturally pale green to golden-orange buds, hand-plucked and "
                "dried to retain **8%–12% moisture** for intense aroma."
            )
        with hc3:
            st.image(I_PEPP, width=130)
            st.markdown("**🔥 Native Black & White Pepper**")
            st.caption(
                "Native *Piper nigrum* prized for **5%–7% piperine** sharp "
                "pungency. Sun-dried unripe berries yield bold **Black Pepper**; "
                "retted ripe berries yield earthy **White Pepper**."
            )
        st.divider()
        st.markdown(
            "🏡 **Coming Soon — The Pakadarpana Nature Stay:** An immersive "
            "farm stay right inside our Chikmagalur estate, operational soon!"
        )
    farm_imgs = list(fetch_farm_gallery(SS.img_ver))
    if not farm_imgs:
        farm_imgs = [I_HERO, I_COFF, I_CARD, I_PEPP]
    st.markdown("#### 📸 Estate & Farm Photo Gallery")
    st.caption(
        "Click any thumbnail cell below to view or use ⬅️ Prev / Next ➡️ "
        "to browse our Chikmagalur farm."
    )
    total_g = len(farm_imgs)
    if SS.gal_idx >= total_g or SS.gal_idx < 0:
        SS.gal_idx = 0
    with st.container(border=True):
        t_idx = 0
        while t_idx < total_g:
            row_c = list(st.columns(4))
            c_step = 0
            while c_step < 4 and t_idx < total_g:
                cell = row_c.pop(0)
                cur_i = t_idx
                img_u = None
                k_i = 0
                for u_item in farm_imgs:
                    if k_i == cur_i:
                        img_u = u_item
                    k_i = k_i + 1
                with cell:
                    st.image(img_u, width=120)
                    btn_lbl = (
                        "🔍 Viewing #" + str(cur_i + 1)
                        if cur_i == SS.gal_idx
                        else "🖼️ View #" + str(cur_i + 1)
                    )
                    b_type = "primary" if cur_i == SS.gal_idx else "secondary"
                    if st.button(
                        btn_lbl,
                        key="gal_thumb_" + str(cur_i),
                        type=b_type,
                    ):
                        SS.gal_idx = cur_i
                        st.rerun()
                t_idx = t_idx + 1
                c_step = c_step + 1
        st.divider()
        nav_c = list(st.columns(3))
        nl = nav_c.pop(0)
        nm = nav_c.pop(0)
        nr = nav_c.pop(0)
        if nl.button("⬅️ Previous Photo"):
            SS.gal_idx = (SS.gal_idx - 1) % total_g
            st.rerun()
        nm.markdown(
            "**Photo " + str(SS.gal_idx + 1) + " of " + str(total_g) + "**"
        )
        if nr.button("Next Photo ➡️"):
            SS.gal_idx = (SS.gal_idx + 1) % total_g
            st.rerun()
        active_img = None
        k_a = 0
        for u_item in farm_imgs:
            if k_a == SS.gal_idx:
                active_img = u_item
            k_a = k_a + 1
        if active_img:
            st.image(active_img, width=520)

elif SS.active_tab == "🔄 History":
    st.subheader("🔄 Your Past Orders")
    if SS.admin_user:
        cloud_all = load_all_orders_from_gsheet()
        if cloud_all:
            existing_ids = [x["order_id"] for x in SS.order_history]
            for co in cloud_all:
                if co["order_id"] not in existing_ids:
                    SS.order_history.append(co)
        f_opts = [
            "My Admin Orders (" + SS.admin_user + ")",
            "All Admins",
            "Admin (MRM)",
            "Admin (HNR)",
            "Admin (SRS)",
            "Admin (ABS)",
            "Customer Orders",
        ]
        sel_f = st.selectbox("Filter Orders By", f_opts)
        my_o = []
        for o in SS.order_history:
            p_by = str(o.get("placed_by", "Customer"))
            if sel_f.startswith("My Admin"):
                if SS.admin_user in p_by:
                    my_o.append(o)
            elif sel_f == "All Admins":
                if "Admin" in p_by or p_by in ADMINS:
                    my_o.append(o)
            elif sel_f == "Customer Orders":
                if p_by == "Customer":
                    my_o.append(o)
            else:
                if sel_f in p_by:
                    my_o.append(o)
        if not my_o:
            st.info("No matching past orders found.")
        else:
            for past in reversed(my_o):
                with st.container(border=True):
                    oid = past["order_id"]
                    pdt = past["date"]
                    p_by = str(past.get("placed_by", "Customer"))
                    cn_s = str(past.get("customer_name", ""))
                    ph_s = str(past.get("phone", ""))
                    hdr_s = "**Order #" + oid + "** • " + pdt + " • 🏷️ `" + p_by + "`"
                    st.markdown(hdr_s)
                    if cn_s or ph_s:
                        st.caption("👤 Customer: " + cn_s + " (+" + ph_s + ")")
                    for line in past["items_lines"]:
                        st.write("• " + line)
                    if past.get("address"):
                        pin_s = str(past.get("pin_code", ""))
                        st.caption("📍 " + past["address"] + " - PIN: " + pin_s)
                    tsv = str(int(round(past["grand_total"])))
                    st.markdown("**Total: Rs." + tsv + "**")
                    bk = "repeat_adm_" + oid
                    if st.button("🔄 Load & Modify", key=bk):
                        SS.cart = past["cart_snapshot"].copy()
                        SS.last_confirmed_id = ""
                        if past.get("customer_name"):
                            SS.adm_cust_name = past["customer_name"]
                        if past.get("phone"):
                            SS.adm_cust_phone = past["phone"]
                        if past.get("address"):
                            SS.adm_cust_addr = past["address"]
                        if past.get("pin_code"):
                            SS.adm_cust_pin = str(past["pin_code"])
                        for pid in SKU_MAP:
                            qv = SS.cart.get(pid, 0)
                            SS["qty_" + pid] = qv
                        SS.active_tab = "🛍️ Products"
                        st.rerun()
    elif not SS.auth_verified:
        st.info("Verify phone in Orders tab to view history.")
    else:
        vp = SS.verified_phone
        cloud_o = load_orders_from_gsheet(vp)
        if cloud_o:
            existing_ids = [x["order_id"] for x in SS.order_history]
            for co in cloud_o:
                if co["order_id"] not in existing_ids:
                    SS.order_history.append(co)
        ah = SS.order_history
        my_o = [o for o in ah if o["phone"] == vp]
        if not my_o:
            st.info("No past orders found for this phone number.")
        else:
            for past in reversed(my_o):
                with st.container(border=True):
                    oid = past["order_id"]
                    pdt = past["date"]
                    st.markdown("**Order #" + oid + "** • " + pdt)
                    for line in past["items_lines"]:
                        st.write("• " + line)
                    if past.get("address"):
                        pin_s = str(past.get("pin_code", ""))
                        st.caption("📍 " + past["address"] + " - PIN: " + pin_s)
                    tsv = str(int(round(past["grand_total"])))
                    st.markdown("**Total: Rs." + tsv + "**")
                    bk = "repeat_" + oid
                    if st.button("🔄 Load & Modify", key=bk):
                        SS.cart = past["cart_snapshot"].copy()
                        SS.last_confirmed_id = ""
                        if past.get("address"):
                            SS.saved_addr = past["address"]
                        if past.get("pin_code"):
                            SS.saved_pin = str(past["pin_code"])
                        for pid in SKU_MAP:
                            qv = SS.cart.get(pid, 0)
                            SS["qty_" + pid] = qv
                        SS.active_tab = "🛍️ Products"
                        st.rerun()

st.divider()
f_cols = list(st.columns([5, 1, 6]))
f_left = f_cols.pop(0)
f_mid = f_cols.pop(0)
f_right = f_cols.pop(0)
with f_mid:
    if st.button("🔄", key="btm_refresh_btn"):
        fetch_prod_images.clear()
        fetch_farm_gallery.clear()
        SS.img_ver = now_ist().strftime("%H%M%S")
        st.rerun()
with f_right:
    if SS.admin_user:
        with st.expander("🛡️ Admin: " + SS.admin_user + " (Active)"):
            st.caption("Logged in as Admin " + SS.admin_user)
            if st.button("🚪 Logout Admin"):
                SS.admin_user = ""
                SS.adm_step_confirmed = False
                st.rerun()
    else:
        with st.expander("🔒 Admin Login"):
            sel_adm = st.selectbox("Select Admin", ADMINS)
            adm_pwd = st.text_input("Password", type="password")
            if st.button("🔑 Login as Admin"):
                if verify_admin_pwd(adm_pwd):
                    SS.admin_user = sel_adm
                    SS.adm_step_confirmed = False
                    cloud_all = load_all_orders_from_gsheet()
                    if cloud_all:
                        existing_ids = [x["order_id"] for x in SS.order_history]
                        for co in cloud_all:
                            if co["order_id"] not in existing_ids:
                                SS.order_history.append(co)
                    st.rerun()
                else:
                    st.error("Invalid Admin Password.")

st.markdown(
    "<div style='text-align:center;color:#5d4037;font-size:13px;"
    "padding:14px 8px 6px 8px;margin-top:8px;border-top:1px solid #e0d6cc;'>"
    "&copy; Skanda Kamadhenu Estates LLP, all rights reserved. "
    "Contact <b>8618628460</b> / <b>9019687566</b> for help"
    "</div>",
    unsafe_allow_html=True,
)
