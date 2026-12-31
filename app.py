import streamlit as st
import requests
import random
import json
import csv
import io
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Pakadarpana")
SS = st.session_state

IST = timezone(timedelta(hours=5, minutes=30))

def now_ist():
    return datetime.now(IST)

def render_coffee_pour_animation():
    svg_parts = [
        "<div style='text-align:center;padding:12px;background:#fdf8f2;",
        "border:1px solid #e6d5c3;border-radius:12px;margin:8px 0;'>",
        "<svg width='240' height='210' viewBox='0 0 240 210' ",
        "xmlns='http://www.w3.org/2000/svg'>",
        "<defs>",
        "<linearGradient id='brass' x1='0%' y1='0%' x2='100%' y2='0%'>",
        "<stop offset='0%' stop-color='#d4af37'/>",
        "<stop offset='50%' stop-color='#fff3b0'/>",
        "<stop offset='100%' stop-color='#aa7c11'/>",
        "</linearGradient>",
        "<linearGradient id=' roast' x1='0%' y1='0%' x2='100%' y2='0%'>",
        "<stop offset='0%' stop-color='#3b1e08'/>",
        "<stop offset='50%' stop-color='#6f3e18'/>",
        "<stop offset='100%' stop-color='#2a1405'/>",
        "</linearGradient>",
        "</defs>",
        "<g>",
        "<animateTransform attributeName='transform' type='rotate' ",
        "values='-18 105 42; -32 105 42; -18 105 42' ",
        "dur='3.2s' repeatCount='indefinite'/>",
        "<ellipse cx='85' cy='38' rx='42' ry='10' fill='url(#brass)' ",
        "stroke='#8a620a' stroke-width='1.5'/>",
        "<path d='M52 38 Q85 56 118 38' fill='url(#brass)'/>",
        "<ellipse cx='88' cy='37' rx='32' ry='6' fill='#4b2509'/>",
        "</g>",
        "<path d='M116 48 Q122 105 120 158' stroke='#4b2509' ",
        "stroke-width='7' stroke-linecap='round' fill='none'>",
        "<animate attributeName='stroke-width' values='6;9;6' ",
        "dur='0.7s' repeatCount='indefinite'/>",
        "</path>",
        "<path d='M117 50 Q121 105 120 158' stroke='#c88a4b' ",
        "stroke-width='2.5' stroke-dasharray='8 6' fill='none'>",
        "<animate attributeName='stroke-dashoffset' values='28;0' ",
        "dur='0.45s' repeatCount='indefinite'/>",
        "</path>",
        "<ellipse cx='120' cy='188' rx='54' ry='11' fill='url(#brass)' ",
        "stroke='#8a620a' stroke-width='1.5'/>",
        "<path d='M88 134 L95 184 Q120 192 145 184 L152 134 Z' ",
        "fill='url(#brass)' stroke='#8a620a' stroke-width='1.5'/>",
        "<ellipse cx='120' cy='134' rx='32' ry='7' fill='#3b1e08' ",
        "stroke='#8a620a' stroke-width='1.2'/>",
        "<ellipse cx='120' cy='133' rx='29' ry='5.5' fill='#f5ebe1'>",
        "<animate attributeName='ry' values='3.5;6.5;4.5' ",
        "dur='1.6s' repeatCount='indefinite'/>",
        "</ellipse>",
        "<circle cx='112' cy='132' r='2.5' fill='#fffaf5' opacity='0.85'>",
        "<animate attributeName='r' values='1.5;3.2;1.5' ",
        "dur='1.1s' repeatCount='indefinite'/>",
        "</circle>",
        "<circle cx='127' cy='134' r='2' fill='#fffaf5' opacity='0.85'>",
        "<animate attributeName='r' values='2.8;1.2;2.8' ",
        "dur='1.3s' repeatCount='indefinite'/>",
        "</circle>",
        "<path d='M106 122 Q100 104 108 88' stroke='#b89f8a' ",
        "stroke-width='2' fill='none' opacity='0.65'>",
        "<animate attributeName='d' ",
        "values='M106 122 Q100 104 108 88;M106 122 Q112 104 104 84;",
        "M106 122 Q100 104 108 88' dur='2.2s' repeatCount='indefinite'/>",
        "</path>",
        "<path d='M134 120 Q140 102 132 86' stroke='#b89f8a' ",
        "stroke-width='2' fill='none' opacity='0.65'>",
        "<animate attributeName='d' ",
        "values='M134 120 Q140 102 132 86;M134 120 Q128 102 136 82;",
        "M134 120 Q140 102 132 86' dur='2.5s' repeatCount='indefinite'/>",
        "</path>",
        "</svg>",
        "<div style='color:#4b2509;font-weight:700;font-size:15px;",
        "margin-top:4px;'>☕ Fresh Chikmagalur Filter Coffee Brewing...</div>",
        "<div style='color:#7c5e44;font-size:12px;'>",
        "Authentic Davara-Tumbler Pour • Order Confirmed!</div>",
        "</div>",
    ]
    st.markdown("".join(svg_parts), unsafe_allow_html=True)

SHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
FARM_FOLDER_ID = "1N10NLwa0ho2EIGjCOq8MmBn-YN-vLpXZ"
PROD_FOLDER_ID = "15_x7mZ0UMVny0TDjivHSLUajeiZ4w-_a"
ADMINS = ["MRM", "HNR", "SRS", "ABS"]
ADMIN_PASS = "Skanda@123"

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
            w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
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

def mk_opt(oid, label, weight_g, price, ship):
    o = dict()
    o["id"] = oid
    o["label"] = label
    o["weight"] = str(weight_g) + "g"
    o["price"] = float(price)
    o["ship"] = float(ship)
    return o

def to_num(val_str, default_val):
    try:
        clean_s = "".join(
            ch for ch in str(val_str) if ch.isdigit() or ch == "."
        )
        return float(clean_s) if clean_s else float(default_val)
    except Exception:
        return float(default_val)

@st.cache_data(ttl=120)
def fetch_sheet_grid():
    u_base = "https://docs.google.com/spreadsheets/d/" + SHEET_ID
    u1 = u_base + "/gviz/tq?tqx=out:csv&sheet=Product%20Catalog"
    u2 = u_base + "/gviz/tq?tqx=out:csv"
    for url in [u1, u2]:
        try:
            r = requests.get(url, timeout=8)
            if r.status_code == 200 and "Table 1" in r.text:
                f = io.StringIO(r.text)
                return list(csv.reader(f))
        except Exception:
            pass
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
        if w_url:
            pr = dict(action="catalog")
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
            r_pad = [str(c).strip() for c in row]
            while len(r_pad) < 7:
                r_pad.append("")
            r_pad.pop(0)
            col_b = r_pad.pop(0)
            col_c = r_pad.pop(0)
            col_d = r_pad.pop(0)
            col_e = r_pad.pop(0)
            col_f = r_pad.pop(0)

            if "Table 1" in col_c or "Table 1" in col_b:
                mode = 1
                continue
            if "Table 2" in col_c or "Table 2" in col_b:
                mode = 2
                continue
            if col_c in ["Products", "Product", ""]:
                continue

            if mode == 1:
                k = col_c.lower()
                d_low = col_d.lower()
                is_in = ("in stock" in d_low) and ("not" not in d_low)
                t1_stock[k] = is_in
                t1_pkg[k] = col_e
            elif mode == 2:
                rec = dict()
                rec["name"] = col_c
                rec["wt"] = int(to_num(col_d, 250))
                rec["price"] = to_num(col_e, 200)
                rec["ship"] = to_num(col_f, 40)
                t2_rows.append(rec)

    if not t1_stock:
        t1_stock["coffee"] = True
        t1_stock["black pepper"] = True
        t1_stock["cardamom"] = True
        t1_stock["cinnamon"] = False
        t1_stock["clove"] = False

    if not t2_rows:
        t2_rows.append(
            dict(name="Coffee 100% Pure", wt=250, price=250.0, ship=40.0)
        )
        t2_rows.append(
            dict(name="Coffee 90% 10% Blend", wt=250, price=200.0, ship=40.0)
        )
        t2_rows.append(
            dict(name="Coffee 80% 10% Blend", wt=250, price=200.0, ship=40.0)
        )
        t2_rows.append(
            dict(name="Black Pepper", wt=250, price=300.0, ship=40.0)
        )
        t2_rows.append(
            dict(name="Cardamom", wt=100, price=500.0, ship=15.0)
        )
        t2_rows.append(
            dict(name="Cardamom", wt=50, price=250.0, ship=10.0)
        )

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
            raw_nm = r2["name"].strip()
            wt_i = r2["wt"]
            pr_f = r2["price"]
            sh_f = r2["ship"]
            if pkey == "coffee":
                lbl = raw_nm
            elif len(matched_t2) > 1:
                lbl = str(wt_i) + "g Pack"
            else:
                lbl = raw_nm
            opts.append(mk_opt(oid, lbl, wt_i, pr_f, sh_f))

        if not opts:
            def_wt = int(to_num(t1_pkg.get(pkey, "100"), 100))
            oid = m["id"] + "_1"
            opts.append(mk_opt(oid, m["name"], def_wt, 200.0, 40.0))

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
            s["ship"] = opt["ship"]
            sku_map[opt["id"]] = s
    return sku_map

def save_order_to_gsheet(orec):
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
    except Exception:
        w_url = ""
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
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
    except Exception:
        w_url = ""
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

def send_whatsapp_text(recipient, text_body):
    try:
        g_id = st.secrets.get("GREEN_ID_INSTANCE", "710722871626")
        g_tk = st.secrets.get("GREEN_API_TOKEN", "")
        u = st.secrets.get("WHATSAPP_API_URL", "")
        t = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        g_id = "710722871626"
        g_tk = ""
        u = ""
        t = ""

    chat_id = str(recipient).strip()
    if "@" not in chat_id:
        chat_id = chat_id + "@c.us"

    if g_tk:
        g_base = "https://7107.api.greenapi.com/waInstance"
        g_url = g_base + str(g_id) + "/sendMessage/" + str(g_tk)
        pld = dict(chatId=chat_id, message=text_body)
        try:
            r = requests.post(g_url, json=pld, timeout=10)
            ok = r.status_code in [200, 201] and "idMessage" in r.text
            return (ok, r.text)
        except Exception as e:
            return (False, str(e))

    if u and "greenapi.com" in u:
        pld = dict(chatId=chat_id, message=text_body)
        try:
            r = requests.post(u, json=pld, timeout=10)
            ok = r.status_code in [200, 201] and "idMessage" in r.text
            return (ok, r.text)
        except Exception as e:
            return (False, str(e))

    if not u or not t:
        return True, "DEMO_MODE_ACTIVE"

    hdr = dict()
    hdr["Authorization"] = "Bearer " + str(t)
    hdr["Content-Type"] = "application/json"
    pld = dict(to=recipient, body=text_body)
    try:
        r = requests.post(u, json=pld, headers=hdr, timeout=10)
        return (r.status_code in [200, 201], r.text)
    except Exception as e:
        return (False, str(e))

def dispatch_order(info):
    oid = info["oid"]
    cn = info["cname"]
    cp_num = info["cphone"]
    ca = info["caddr"]
    cpin = info["cpin"]
    lines = info["lines"]
    sub = info["sub"]
    ship = info["ship"]
    tot = info["tot"]
    is_adm = info.get("is_admin", False)
    p_by = info.get("placed_by", "Customer")
    d_mode = info.get("deliv_mode", "Shipment")

    NL = chr(10)
    SEP = "--------------------------------"
    ts = now_ist().strftime("%d %b %Y, %I:%M %p IST")
    one_addr = " ".join(str(ca).splitlines()).strip()
    if d_mode == "Pickup / Delivery":
        full_addr = "Pickup / Direct Delivery"
    else:
        full_addr = one_addr + " - PIN: " + str(cpin)

    inv_items = []
    idx_n = 1
    for l in lines:
        inv_items.append(str(idx_n) + ". " + l)
        idx_n = idx_n + 1
    items_block = NL.join(inv_items)

    sub_s = "Rs. " + str(int(round(sub)))
    if ship == 0:
        ship_s = "Rs. 0 (" + d_mode + ")"
    else:
        ship_s = "Rs. " + str(int(round(ship)))
    tot_s = "Rs. " + str(int(round(tot)))

    cp = []
    cp.append("*PAKADARPANA*")
    cp.append("_Chikmagalur Estate Coffee & Spices_")
    cp.append(SEP)
    cp.append("*ORDER INVOICE*")
    cp.append("Invoice No : #" + str(oid))
    cp.append("Date       : " + str(ts))
    cp.append("Customer   : " + str(cn))
    cp.append("Mobile     : +" + str(cp_num))
    cp.append(SEP)
    cp.append("*ITEMS ORDERED*")
    cp.append(items_block)
    cp.append(SEP)
    cp.append("Items Subtotal : " + sub_s)
    cp.append("Shipping Fee   : " + ship_s)
    cp.append("*GRAND TOTAL   : " + tot_s + "*")
    cp.append(SEP)
    cp.append("*DELIVERY DETAILS*")
    cp.append(full_addr)
    cp.append(SEP)
    cp.append("Thank you for shopping with Pakadarpana!")
    cust_msg = NL.join(cp)

    try:
        dg = "918618628460@c.us"
        grp = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", dg)
    except Exception:
        grp = "918618628460@c.us"

    op = []
    op.append("*PAKADARPANA - NEW ORDER DISPATCH*")
    op.append(SEP)
    op.append("Order ID   : #" + str(oid))
    op.append("Date       : " + str(ts))
    op.append("Placed By  : " + str(p_by))
    op.append("Mode       : " + str(d_mode))
    op.append("Customer   : " + str(cn))
    op.append("WhatsApp   : +" + str(cp_num))
    op.append(SEP)
    op.append("*ORDER ITEMS*")
    op.append(items_block)
    op.append(SEP)
    op.append("Items Subtotal : " + sub_s)
    op.append("Shipping Fee   : " + ship_s)
    op.append("*TOTAL PAYABLE : " + tot_s + "*")
    op.append(SEP)
    op.append("*SHIP / DELIVER TO*")
    op.append(full_addr)
    owner_msg = NL.join(op)

    if is_adm:
        ok2, _ = send_whatsapp_text(grp, owner_msg)
        return True, ok2, cust_msg, owner_msg

    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(send_whatsapp_text, cp_num, cust_msg)
        f2 = ex.submit(send_whatsapp_text, grp, owner_msg)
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

PRODUCTS = get_catalog()
SKU_MAP = build_sku_map(PRODUCTS)

top_cols = list(st.columns(2))
tl_col = top_cols.pop(0)
tr_col = top_cols.pop(0)
with tl_col:
    st.title("🌿 PAKADARPANA")
with tr_col:
    if SS.admin_user:
        st.success("🛡️ Admin Mode: **" + SS.admin_user + "**")

sub_t1 = "Pure Artisanal Spices & Estate Coffee "
sub_t2 = "from our farm in Chikmagalur to your Kitchen"
st.caption(sub_t1 + sub_t2)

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

st.divider()

if SS.active_tab == "🛍️ Products":
    st.image(I_HERO, use_container_width=True)
    hdr_cols = list(st.columns(2))
    hc_left = hdr_cols.pop(0)
    hc_right = hdr_cols.pop(0)
    hc_left.subheader("✨ Select Your Fresh Harvest")
    if hc_right.button("🔄 Refresh Catalog & Images"):
        fetch_sheet_grid.clear()
        fetch_prod_images.clear()
        fetch_farm_gallery.clear()
        SS.img_ver = now_ist().strftime("%H%M%S")
        st.rerun()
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
                sh_s = str(int(s_opt["ship"]))
                ws = s_opt["weight"]
                pr_line = "**Rs." + ps + "** / " + ws
                sh_line = " *(+ Rs." + sh_s + " shipping)*"
                st.markdown(pr_line + sh_line)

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
    r_shp = 0.0
    for i, q in list(SS.cart.items()):
        if i in SKU_MAP:
            tot_i = tot_i + q
            r_sub = r_sub + (SKU_MAP[i]["price"] * q)
            r_shp = r_shp + (SKU_MAP[i]["ship"] * q)
        else:
            del SS.cart[i]

    st.divider()
    if tot_i > 0:
        SS.last_confirmed_id = ""
        r_tot = r_sub + r_shp
        bm1 = "🛒 " + str(tot_i) + " pack(s) • Products: Rs." + str(int(r_sub))
        bm2 = " + Shipping: Rs." + str(int(r_shp))
        bm3 = " = **Total: Rs." + str(int(r_tot)) + "**"
        st.success(bm1 + bm2 + bm3)
        if st.button("Proceed to Checkout ➡️", type="primary"):
            SS.adm_step_confirmed = False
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
                    render_coffee_pour_animation()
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
            tbl_rows.append("| Item | Qty | Price | Ship | Total |")
            tbl_rows.append("|:---|:---|:---|:---|:---|")

            for pid, qty in SS.cart.items():
                if pid in SKU_MAP:
                    pr = SKU_MAP[pid]
                    lc = pr["price"] * qty
                    l_sh = 0.0 if d_mode == "Pickup / Delivery" else (pr["ship"] * qty)
                    l_tot = lc + l_sh
                    p_sub = p_sub + lc
                    sh_c = sh_c + l_sh
                    lcs = str(int(round(lc)))
                    lshs = str(int(round(l_sh)))
                    ltots = str(int(round(l_tot)))
                    lp1 = pr["name"] + " (" + pr["weight"] + ")"
                    lp2 = " x " + str(qty) + " = Rs." + lcs + " (+Rs." + lshs + " ship)"
                    i_lines.append(lp1 + lp2)
                    c1_s = "| " + lp1 + " | " + str(qty)
                    c2_s = " | Rs." + lcs + " | Rs." + lshs
                    c3_s = " | **Rs." + ltots + "** |"
                    tbl_rows.append(c1_s + c2_s + c3_s)

            g_tot = p_sub + sh_c
            subs = str(int(round(p_sub)))
            shps = str(int(round(sh_c)))
            gts = str(int(round(g_tot)))

            tbl_rows.append("| *Product Subtotal* | | **Rs." + subs + "** | | |")
            tbl_rows.append("| *Total Shipping* | | | **Rs." + shps + "** | |")
            tbl_rows.append("| **GRAND TOTAL** | | | | **Rs." + gts + "** |")

            with st.container(border=True):
                st.markdown("**📦 Order Summary (Admin: " + adm_id + ")**")
                info_line = "👤 **Customer:** " + v_n + " (+" + v_p + ") • **Mode:** " + d_mode
                st.caption(info_line)
                if d_mode == "Shipment":
                    st.caption("📍 **Ship To:** " + c_addr + " - PIN: " + c_pin)
                st.markdown(chr(10).join(tbl_rows))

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
                    inf["ship"] = sh_c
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
                        orec["shipping_cost"] = sh_c
                        orec["grand_total"] = g_tot
                        orec["placed_by"] = p_by_tag
                        SS.order_history.append(orec)
                        save_order_to_gsheet(orec)
                    SS.cart = dict()
                    for pid in SKU_MAP:
                        SS["qty_" + pid] = 0
                    SS.last_confirmed_id = oid
                    SS.adm_step_confirmed = False
                    SS.show_balloons = True
                    st.rerun()

    elif not SS.auth_verified:
        st.subheader("🔐 Verify Your WhatsApp Number")
        st.write("Verify your mobile number with a 4-digit PIN.")
        with st.container(border=True):
            cnm = SS.customer_name
            name_in = st.text_input("Your Full Name *", value=cnm)
            pph = SS.pending_phone
            phone_in = st.text_input("10-Digit Mobile *", value=pph)
            if st.button("📲 Send 4-Digit PIN on WhatsApp"):
                dgts = "".join(filter(str.isdigit, phone_in))
                if len(dgts) == 10:
                    dgts = "91" + dgts
                if not name_in.strip() or len(dgts) < 12:
                    st.error("Enter name and 10-digit number.")
                else:
                    pc = str(random.randint(1000, 9999))
                    SS.generated_pin = pc
                    SS.pending_phone = dgts
                    SS.customer_name = name_in.strip()
                    om = "Pakadarpana Verification PIN: *" + pc + "*"
                    ok, mode = send_whatsapp_text(dgts, om)
                    if mode == "DEMO_MODE_ACTIVE":
                        st.info("Demo Mode PIN: " + pc)
                    elif ok:
                        st.success("PIN sent to WhatsApp +" + dgts)
                    else:
                        st.info("Verification PIN: " + pc)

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
                    render_coffee_pour_animation()
                oid = SS.last_confirmed_id
                st.button("✅ Order Placed", disabled=True)
                st.success("🎉 Order #" + oid + " Confirmed! Invoice sent to WhatsApp.")
                n_c = list(st.columns(2))
                nc_left = n_c.pop(0)
                nc_right = n_c.pop(0)
                if nc_left.button("🛍️ Start New Order"):
                    SS.last_confirmed_id = ""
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
        else:
            p_sub = 0.0
            sh_c = 0.0
            i_lines = []
            tbl_rows = []
            tbl_rows.append("| Item | Qty | Price | Ship | Total |")
            tbl_rows.append("|:---|:---|:---|:---|:---|")

            for pid, qty in SS.cart.items():
                if pid in SKU_MAP:
                    pr = SKU_MAP[pid]
                    lc = pr["price"] * qty
                    l_sh = pr["ship"] * qty
                    l_tot = lc + l_sh
                    p_sub = p_sub + lc
                    sh_c = sh_c + l_sh
                    up = str(int(pr["price"]))
                    ush = str(int(pr["ship"]))
                    lcs = str(int(round(lc)))
                    lshs = str(int(round(l_sh)))
                    ltots = str(int(round(l_tot)))
                    lp1 = pr["name"] + " (" + pr["weight"] + ")"
                    lp2 = " x " + str(qty) + " = Rs." + lcs + " (+Rs." + lshs + " ship)"
                    i_lines.append(lp1 + lp2)
                    c1_s = "| " + lp1 + " | " + str(qty)
                    c2_s = " | Rs." + lcs + " | Rs." + lshs
                    c3_s = " | **Rs." + ltots + "** |"
                    tbl_rows.append(c1_s + c2_s + c3_s)

            g_tot = p_sub + sh_c
            subs = str(int(round(p_sub)))
            shps = str(int(round(sh_c)))
            gts = str(int(round(g_tot)))

            tbl_rows.append("| *Product Subtotal* | | **Rs." + subs + "** | | |")
            tbl_rows.append("| *Total Shipping* | | | **Rs." + shps + "** | |")
            tbl_rows.append("| **GRAND TOTAL** | | | | **Rs." + gts + "** |")

            with st.container(border=True):
                st.markdown("**📦 Order Summary**")
                st.markdown(chr(10).join(tbl_rows))

                st.markdown("**📍 Delivery Details** *(Mandatory)*")
                addr_cols = list(st.columns(2))
                ad_left = addr_cols.pop(0)
                ad_right = addr_cols.pop(0)
                with ad_left:
                    d_addr = st.text_input(
                        "Street Address (House, Street, Area, City) *",
                        value=SS.saved_addr,
                        placeholder="e.g., 1012 Gokhale Rd, RR Nagar, Blr",
                    )
                with ad_right:
                    d_pin = st.text_input(
                        "PIN Code (6-Digit) *",
                        value=SS.saved_pin,
                        max_chars=6,
                        placeholder="e.g., 560098",
                    )

                a_c = list(st.columns(2))
                ac_left = a_c.pop(0)
                ac_right = a_c.pop(0)
                if ac_left.button("⬅️ Edit Items"):
                    SS.active_tab = "🛍️ Products"
                    st.rerun()

                if ac_right.button("✅ Place Order", type="primary"):
                    clean_addr = d_addr.strip()
                    clean_pin = d_pin.strip()
                    if not clean_addr or len(clean_addr) < 5:
                        st.error("Street Address is mandatory (min 5 chars).")
                    elif not clean_pin.isdigit() or len(clean_pin) != 6:
                        st.error("6-Digit numerical PIN Code is mandatory.")
                    else:
                        SS.saved_addr = clean_addr
                        SS.saved_pin = clean_pin
                        oid = now_ist().strftime("PKD%m%d%H%M%S")
                        inf = dict(oid=oid, cname=v_n, cphone=v_p)
                        inf["caddr"] = clean_addr
                        inf["cpin"] = clean_pin
                        inf["lines"] = i_lines
                        inf["sub"] = p_sub
                        inf["ship"] = sh_c
                        inf["tot"] = g_tot
                        inf["is_admin"] = False
                        inf["placed_by"] = "Customer"
                        inf["deliv_mode"] = "Shipment"
                        with st.spinner("Generating Invoice & Sending WhatsApp..."):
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
                            orec["shipping_cost"] = sh_c
                            orec["grand_total"] = g_tot
                            orec["placed_by"] = "Customer"
                            SS.order_history.append(orec)
                            save_order_to_gsheet(orec)
                        SS.cart = dict()
                        for pid in SKU_MAP:
                            SS["qty_" + pid] = 0
                        SS.last_confirmed_id = oid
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
                    psv = str(round(past["product_subtotal"], 2))
                    ssv = str(round(past["shipping_cost"], 2))
                    tsv = str(round(past["grand_total"], 2))
                    st.caption("Prod: Rs." + psv + " | Ship: Rs." + ssv)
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
                    psv = str(round(past["product_subtotal"], 2))
                    ssv = str(round(past["shipping_cost"], 2))
                    tsv = str(round(past["grand_total"], 2))
                    st.caption("Prod: Rs." + psv + " | Ship: Rs." + ssv)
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
f_cols = list(st.columns(2))
f_left = f_cols.pop(0)
f_right = f_cols.pop(0)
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
                if adm_pwd == ADMIN_PASS:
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
