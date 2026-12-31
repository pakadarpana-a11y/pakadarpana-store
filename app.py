import streamlit as st
import requests
import random
import json
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

st.set_page_config(page_title="Pakadarpana")
SS = st.session_state

CDN = "https://lh3.googleusercontent.com/d/"
I_HERO = CDN + "19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo=w1200"
I_CARD = CDN + "18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi=w800"
I_PEPP = CDN + "1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf=w800"
I_CINN = CDN + "1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo=w800"
I_CLOV = CDN + "1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd=w800"
I_COFF = CDN + "13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53=w800"

def mk_blend(bid, label, price, weight):
    b = dict()
    b["id"] = bid
    b["label"] = label
    b["price"] = price
    b["weight"] = weight
    return b

def get_catalog():
    p_p = 250.0
    w_p = "250g"
    p_9 = 200.0
    w_9 = "250g"
    p_8 = 200.0
    w_8 = "250g"

    p_pep = 300.0
    w_pep = "200g"
    p_crd = 500.0
    p_cin = 200.0
    p_clv = 200.0

    blends = []
    l1 = "Pure Coffee"
    l2 = "90% Coffee 10% Chicory"
    l3 = "80% Coffee 20% Chicory"
    blends.append(mk_blend("C_PURE", l1, p_p, w_p))
    blends.append(mk_blend("C_90_10", l2, p_9, w_9))
    blends.append(mk_blend("C_80_20", l3, p_8, w_8))

    items = []

    c1 = dict()
    c1["id"] = "COFFEE"
    c1["is_coffee"] = True
    c1["name"] = "Estate Roasted Filter Coffee"
    c1["weight"] = w_p
    c1["price"] = p_p
    c1["badge"] = "☕ Shade-Grown Estate Roast"
    c1["tag"] = "South Indian Artisanal Blend"
    c1["desc"] = "Slow-roasted highland beans for rich aroma."
    c1["img"] = I_COFF
    c1["blends"] = blends
    items.append(c1)

    c2 = dict()
    c2["id"] = "PEPPER"
    c2["is_coffee"] = False
    c2["name"] = "Black Pepper"
    c2["weight"] = w_pep
    c2["price"] = p_pep
    c2["badge"] = "🔥 High-Piperine Harvest"
    c2["tag"] = "Sun-Dried Estate Black Gold"
    c2["desc"] = "Vine-ripened and sun-dried for bold heat."
    c2["img"] = I_PEPP
    items.append(c2)

    c3 = dict()
    c3["id"] = "CARDAMOM"
    c3["is_coffee"] = False
    c3["name"] = "Cardamom"
    c3["weight"] = "100g"
    c3["price"] = p_crd
    c3["badge"] = "🏆 8mm+ Bold Export Grade"
    c3["tag"] = "Western Ghats Green Pods"
    c3["desc"] = "Bold green pods bursting with sweet oils."
    c3["img"] = I_CARD
    items.append(c3)

    c4 = dict()
    c4["id"] = "CINNAMON"
    c4["is_coffee"] = False
    c4["name"] = "Cinnamon"
    c4["weight"] = "100g"
    c4["price"] = p_cin
    c4["badge"] = "🌿 Pure Aromatic Bark"
    c4["tag"] = "Sweet & Fragrant Quills"
    c4["desc"] = "Hand-rolled quills with sweet-spicy aroma."
    c4["img"] = I_CINN
    items.append(c4)

    c5 = dict()
    c5["id"] = "CLOVE"
    c5["is_coffee"] = False
    c5["name"] = "Hand-Picked Whole Cloves"
    c5["weight"] = "50g"
    c5["price"] = p_clv
    c5["badge"] = "✨ Oil-Rich Whole Buds"
    c5["tag"] = "Hand-Sorted Whole Laung"
    c5["desc"] = "Plump whole clove buds rich in natural oil."
    c5["img"] = I_CLOV
    items.append(c5)

    return items

def build_sku_map(catalog):
    sku_map = dict()
    for p in catalog:
        if p["is_coffee"]:
            for b in p["blends"]:
                s = dict()
                s["id"] = b["id"]
                s["name"] = p["name"] + " - " + b["label"]
                s["weight"] = b["weight"]
                s["price"] = b["price"]
                sku_map[b["id"]] = s
        else:
            s = dict()
            s["id"] = p["id"]
            s["name"] = p["name"]
            s["weight"] = p["weight"]
            s["price"] = p["price"]
            sku_map[p["id"]] = s
    return sku_map

def save_order_to_gsheet(orec):
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
    except Exception:
        w_url = ""
    if not w_url:
        return False
    pld = dict()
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
    try:
        r = requests.post(w_url, json=pld, timeout=10)
        return r.status_code == 200
    except Exception:
        return False

def load_orders_from_gsheet(phone_str):
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
    except Exception:
        w_url = ""
    if not w_url:
        return []
    try:
        r = requests.get(w_url, timeout=10)
        if r.status_code != 200:
            return []
        rows = r.json()
        out = []
        for row in rows:
            r_ph = str(row.get("phone", "")).strip()
            if r_ph == str(phone_str).strip():
                rec = dict()
                rec["order_id"] = str(row.get("order_id", ""))
                rec["date"] = str(row.get("date", ""))
                rec["phone"] = r_ph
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
                out.append(rec)
        return out
    except Exception:
        return []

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

    NL = chr(10)
    bullets = NL.join(["  - " + l for l in lines])
    ts = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    full_addr = str(ca) + " - PIN: " + str(cpin)

    cp = []
    cp.append("🌿 *Thank You from Pakadarpana!*")
    cp.append("🧾 *Order ID:* #" + str(oid))
    cp.append("👤 *Customer:* " + str(cn))
    cp.append("📅 *Date:* " + str(ts))
    cp.append("🛍️ *Items Ordered:*")
    cp.append(bullets)
    cp.append("💵 *Product Cost:* Rs." + str(round(sub, 2)))
    cp.append("🚚 *Shipment Cost:* Rs." + str(round(ship, 2)))
    cp.append("💰 *Grand Total:* Rs." + str(round(tot, 2)))
    cp.append("📍 *Address:* " + full_addr)
    cust_msg = NL.join(cp)

    try:
        dg = "918310598834@c.us"
        grp = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", dg)
    except Exception:
        grp = "918310598834@c.us"

    op = []
    op.append("🚨 *NEW ORDER — #" + str(oid) + "*")
    op.append("👤 *Customer:* " + str(cn))
    op.append("📱 *WhatsApp:* +" + str(cp_num))
    op.append("📍 *Address:* " + full_addr)
    op.append("📦 *Order Breakdown:*")
    op.append(bullets)
    op.append("💵 *Product Total:* Rs." + str(round(sub, 2)))
    op.append("🚚 *Shipment Fee:* Rs." + str(round(ship, 2)))
    op.append("💰 *Total:* Rs." + str(round(tot, 2)))
    owner_msg = NL.join(op)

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

PRODUCTS = get_catalog()
SKU_MAP = build_sku_map(PRODUCTS)

st.title("🌿 PAKADARPANA")
st.caption("Pure Artisanal Spices & Estate Coffee")

TABS = ["🛍️ Products", "📦 Orders", "🌿 About Us", "🔄 History"]
c_i = TABS.index(SS.active_tab)
sel_t = st.radio("Nav", TABS, index=c_i, horizontal=True)
if sel_t != SS.active_tab:
    SS.active_tab = sel_t
    st.rerun()

st.divider()

if SS.active_tab == "🛍️ Products":
    st.image(I_HERO, use_container_width=True)
    st.subheader("✨ Select Your Fresh Harvest")
    st.caption("Select blend and quantities below.")

    for prod in PRODUCTS:
        with st.container(border=True):
            st.caption(prod["badge"])
            col_left, col
