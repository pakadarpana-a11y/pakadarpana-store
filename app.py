import streamlit as st
import requests
import random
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

def send_whatsapp_text(recipient, text_body):
    try:
        u = st.secrets.get("WHATSAPP_API_URL", "")
        t = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        u = ""
        t = ""
    if not u or not t:
        return True, "DEMO_MODE_ACTIVE"
    hdr = dict()
    auth_val = "Bearer " + str(t)
    hdr["Authorization"] = auth_val
    hdr["Content-Type"] = "application/json"
    pld = dict(to=recipient, body=text_body)
    try:
        r = requests.post(u, json=pld, headers=hdr)
        return (r.status_code in [200, 201], r.text)
    except Exception as e:
        return (False, str(e))

def dispatch_order(info):
    oid = info["oid"]
    cn = info["cname"]
    cp_num = info["cphone"]
    ca = info["caddr"]
    lines = info["lines"]
    sub = info["sub"]
    ship = info["ship"]
    tot = info["tot"]

    NL = chr(10)
    bullets = NL.join(["  - " + l for l in lines])
    ts = datetime.now().strftime("%d-%b-%Y %I:%M %p")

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
    cp.append("📍 *Address:* " + str(ca))
    cust_msg = NL.join(cp)

    try:
        dg = "1203630000000000@g.us"
        grp = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", dg)
    except Exception:
        grp = "1203630000000000@g.us"

    op = []
    op.append("🚨 *NEW ORDER — #" + str(oid) + "*")
    op.append("👤 *Customer:* " + str(cn))
    op.append("📱 *WhatsApp:* +" + str(cp_num))
    op.append("📍 *Address:* " + str(ca))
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
            cols_p = st.columns(2)
            with cols_p[0]:
                st.image(prod["img"], use_container_width=True)
            with cols_p[1]:
                st.markdown("#### " + prod["name"])
                st.caption(prod["tag"])
                st.write(prod["desc"])

                if prod["is_coffee"]:
                    bls = [b["label"] for b in prod["blends"]]
                    s_l = st.radio("Select
