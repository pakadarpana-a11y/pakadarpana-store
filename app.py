import streamlit as st
import pandas as pd
import requests
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

st.set_page_config(page_title="Pakadarpana | Spices & Coffee", page_icon="🌿", layout="centered")

GSHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
GSHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/" + GSHEET_ID + "/export?format=csv"
CDN = "https://lh3.googleusercontent.com/d/"

IMG_HERO = CDN + "19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo=w1200"
IMG_CARDAMOM = CDN + "18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi=w800"
IMG_PEPPER = CDN + "1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf=w800"
IMG_CINNAMON = CDN + "1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo=w800"
IMG_CLOVE = CDN + "1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd=w800"
IMG_COFFEE = CDN + "13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53=w800"

def get_catalog():
    items = []
    c1 = dict(id="P1", name="Malabar Green Cardamom", weight="100g", price=350.0, badge="🏆 8mm+ Bold Export Grade", tag="Hand-picked Western Ghats Green Pods", desc="Harvested at peak maturity from misty estates, our bold emerald-green cardamom pods burst with sweet floral essential oils.", img=IMG_CARDAMOM)
    c2 = dict(id="P2", name="Tellicherry Black Pepper", weight="200g", price=220.0, badge="🔥 High-Piperine Tellicherry", tag="Sun-Dried Estate Black Gold", desc="Vine-ripened and naturally sun-dried to lock in a bold woody aroma and sharp lingering heat.", img=IMG_PEPPER)
    c3 = dict(id="P3", name="Artisanal Whole Cinnamon", weight="100g", price=190.0, badge="🌿 Pure Aromatic Bark", tag="Sweet, Warm & Fragrant Quills", desc="Delicately hand-rolled quills with a warm sweet-spicy fragrance and zero harsh bitterness.", img=IMG_CINNAMON)
    c4 = dict(id="P4", name="Hand-Picked Whole Cloves", weight="100g", price=260.0, badge="✨ Oil-Rich Whole Buds", tag="Hand-Sorted Whole Laung", desc="Plump reddish-brown whole clove buds brimming with natural eugenol oil and warming sweetness.", img=IMG_CLOVE)
    c5 = dict(id="P5", name="Estate Roasted Filter Coffee", weight="250g", price=280.0, badge="☕ Shade-Grown Estate Roast", tag="South Indian Artisanal Blend", desc="Slow-roasted in small batches from highland beans. Brews a thick velvety decoction with dark cocoa notes.", img=IMG_COFFEE)
    items.append(c1)
    items.append(c2)
    items.append(c3)
    items.append(c4)
    items.append(c5)
    return items

def send_whatsapp_text(recipient, text_body):
    try:
        api_url = st.secrets.get("WHATSAPP_API_URL", "")
        api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        api_url = ""
        api_token = ""
    if not api_url or not api_token:
        return True, "DEMO_MODE_ACTIVE"
    req_headers = dict([("Authorization", "Bearer " + str(api_token)), ("Content-Type", "application/json")])
    req_payload = dict(to=recipient, body=text_body)
    try:
        resp = requests.post(api_url, json=req_payload, headers=req_headers, timeout=10)
        return (resp.status_code in [200, 201], resp.text)
    except Exception as e:
        return (False, str(e))

def dispatch_order(order_id, cust_name, cust_phone, cust_address, items_lines, sub, ship, total):
    bullets = "\n".join(["  - " + line for line in items_lines])
    ts = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    cust_msg = "🌿 *Thank You for Ordering with Pakadarpana!*\n\n🧾 *Order ID:* #" + str(order_id) + "\n👤 *Customer:* " + str(cust_name) + "\n📅 *Date:* " + str(ts) + "\n\n🛍️ *Items Ordered:*\n" + bullets + "\n\n💵 *Product Cost:* Rs." + str(round(sub, 2)) + "\n🚚 *Shipment Cost:* Rs." + str(round(ship, 2)) + "\n💰 *Grand Total:* *Rs." + str(round(total, 2)) + "*\n\n📍 *Delivery Address:* " + str(cust_address)
    try:
        grp_id = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", "1203630000000000@g.us")
    except Exception:
        grp_id = "1203630000000000@g.us"
    owner_msg = "🚨 *NEW ORDER — #" + str(order_id) + "*\n\n👤 *Customer:* " + str(cust_name) + "\n📱 *WhatsApp:* +" + str(cust_phone) + "\n📍 *Address:* " + str(cust_address) + "\n\n📦 *Order Breakdown:*\n" + bullets + "\n\n💵 *Product Total:* Rs." + str(round(sub, 2)) + "\n🚚 *Shipment Fee:* Rs." + str(round(ship, 2)) + "\n💰 *Total Collectible:* *Rs." + str(round(total, 2)) + "*"
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(send_whatsapp_text, cust_phone, cust_msg)
        f2 = ex.submit(send_whatsapp_text, grp_id, owner_msg)
        ok1, _ = f1.result()
        ok2, _ = f2.result()
    return ok1, ok2, cust_msg, owner_msg

if "cart" not in st.session_state:
    st.session_state.cart = dict()
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "🛍️ Products"
if "auth_verified" not in st.session_state:
    st.session_state.auth_verified = False
if "verified_phone" not in st.session_state:
    st.session_state.verified_phone = ""
if "customer_name" not in st.session_state:
    st.session_state.customer_name = ""
if "generated_pin" not in st.session_state:
    st.session_state.generated_pin = None
if "pending_phone" not in st.session_state:
    st.session_state.pending_phone = ""
if "order_history" not in st.session_state:
    st.session_state.order_history = []

PRODUCTS = get_catalog()
PRODUCT_MAP = dict((p["id"], p) for p in PRODUCTS)

st.title("🌿 PAKADARPANA")
st.caption("Pure Artisanal Spices & Estate Coffee • Direct from the Ghats")

TABS = ["🛍️ Products", "📦 Orders", "🌿 About Us", "🔄 History"]
selected_tab = st.radio("Navigation", options=TABS, index=TABS.index(st.session_state.active_tab), horizontal=True, label_visibility="collapsed")
if selected_tab != st.session_state.active_tab:
    st.session_state.active_tab = selected_tab
    st.rerun()

st.divider()

if st.session_state.active_tab == "🛍️ Products":
    st.image(IMG_HERO, caption="Hand-crafted spices & roast coffee", use_container_width=True)
    st.subheader("✨ Select Your Fresh Harvest")
    st.caption("Select quantities below, then tap Proceed to Checkout.")

    for prod in PRODUCTS:
        pid = prod["id"]
        cur_qty = int(st.session_state.cart.get(pid, 0))
        with st.container(border=True):
            st.caption(prod["badge"])
            cols_prod = st.columns(2)
            with cols_prod[0]:
                st.image(prod["img"], use_container_width=True)
            with cols_prod[1]:
                st.markdown("#### " + prod["name"])
                st.caption(prod["tag"])
                st.write(prod["desc"])
                st.markdown("**Rs." + str(int(prod["price"])) + "** / " + prod["weight"] + " pack")
                qty_val = st.number_input("Quantity", min_value=0, max_value=50, value=cur_qty, step=1, key="qty_" + pid)
                if qty_val > 0:
                    st.session_state.cart[pid] = qty_val
                elif pid in st.session_state.cart:
                    del st.session_state.cart[pid]

    tot_items = sum(st.session_state.cart.values())
    run_sub = sum(PRODUCT_MAP[i]["price"] * q for i, q in st.session_state.cart.items() if i in PRODUCT_MAP)
    st.divider()
    if tot_items > 0:
        st.success("🛒 " + str(tot_items) + " pack(s) in basket • Subtotal: Rs." + str(round(run_sub, 2)))
        if st.button("Proceed to Checkout ➡️", type="primary", use_container_width=True):
            st.session_state.active_tab = "📦 Orders"
            st.rerun()
    else:
        st.info("👆 Select at least 1 product above to unlock Checkout.")

elif st.session_state.active_tab == "📦 Orders":
    if not st.session_state.auth_verified:
        st.subheader("🔐 Verify Your WhatsApp Number")
        st.write("Verify your mobile number with a 4-digit WhatsApp PIN before viewing your order summary.")
        with st.container(border=True):
            name_in = st.text_input("Your Full Name", value=st.session_state.customer_name)
            phone_in = st.text_input("10-Digit WhatsApp Mobile Number", value=st.session_state.pending_phone, max_chars=12)
            if st.button("📲 Send 4-Digit PIN on WhatsApp", use_container_width=True):
                digits = "".join(filter(str.isdigit, phone_in))
                if len(digits) == 10:
                    digits = "91" + digits
                if not name_in.strip() or len(digits) < 12:
                    st.error("Enter your name and a valid 10-digit WhatsApp number.")
                else:
                    pin_code = str(random.randint(1000, 9999))
                    st.session_state.generated_pin = pin_code
                    st.session_state.pending_phone = digits
                    st.session_state.customer_name = name_in.strip()
                    otp_msg = "🔐 *Pakadarpana PIN:* *" + pin_code + "*\nUse this PIN to complete your order."
                    ok, mode = send_whatsapp_text(digits, otp_msg)
                    if mode == "DEMO_MODE_ACTIVE":
                        st.info("🧪 Demo Mode: Your 4-digit WhatsApp PIN is " + pin_code)
                    elif ok:
                        st.success("✅ PIN sent to +" + digits)
                    else:
                        st.warning("Fallback PIN: " + pin_code)

            if st.session_state.generated_pin:
                st.divider()
                entered_pin = st.text_input("Enter 4-Digit PIN", max_chars=4, type="password")
                if st.button("🔓 Verify PIN & View Order", type="primary", use_container_width=True):
                    if entered_pin.strip() == st.session_state.generated_pin:
                        st.session_state.auth_verified = True
                        st.session_state.verified_phone = st.session_state.pending_phone
                        st.rerun()
                    else:
                        st.error("❌ Incorrect 4-digit PIN.")
    else:
        v_name = st.session_state.customer_name
        v_phone = st.session_state.verified_phone
        top_cols = st.columns(2)
        top_cols[0].markdown("✅ **Verified:** " + v_name + " (+" + v_phone + ")")
        if top_cols[1].button("Change Phone"):
            st.session_state.auth_verified = False
            st.session_state.generated_pin = None
            st.rerun()

        st.subheader("📦 Your Order Summary")
        if not st.session_state.cart:
            st.warning("Your cart is currently empty.")
            if st.button("⬅️ Browse Products"):
                st.session_state.active_tab = "🛍️ Products"
                st.rerun()
        else:
            product_subtotal = 0.0
            items_lines = []
            with st.container(border=True):
                for pid, qty in st.session_state.cart.items():
                    if pid in PRODUCT_MAP:
                        prod = PRODUCT_MAP[pid]
                        line_cost = prod["price"] * qty
                        product_subtotal += line_cost
                        line_str = prod["name"] + " (" + prod["weight"] + ") x " + str(qty) + " = Rs." + str(round(line_cost, 2))
                        items_lines.append(line_str)
                        r_cols = st.columns(2)
                        r_cols[0].markdown("**" + prod["name"] + "** (" + prod["weight"] + ")")
                        r_cols[0].caption("Qty: " + str(qty) + " x Rs." + str(int(prod["price"])))
                        r_cols[1].markdown("**Rs." + str(round(line_cost, 2)) + "**")
                        st.divider()

                FLAT_SHIP = 60.0
                FREE_THRESH = 999.0
                shipping_cost = 0.0 if product_subtotal >= FREE_THRESH else FLAT_SHIP
                grand_total = product_subtotal + shipping_cost

                s_cols = st.columns(2)
                s_cols[0].write("💵 **Total Product Cost:**")
                s_cols[1].markdown("**Rs." + str(round(product_subtotal, 2)) + "**")

                sh_cols = st.columns(2)
                sh_cols[0].write("🚚 **Shipment Cost:**")
                if shipping_cost == 0:
                    sh_cols[1].markdown("**FREE (Rs.0.00)**")
                else:
                    sh_cols[1].markdown("**Rs." + str(round(shipping_cost, 2)) + "**")
                    rem = int(FREE_THRESH - product_subtotal)
                    st.caption("💡 Add Rs." + str(rem) + " more for FREE Shipment!")

                st.divider()
                g_cols = st.columns(2)
                g_cols[0].markdown("### **Grand Total:**")
                g_cols[1].markdown("### **Rs." + str(round(grand_total, 2)) + "**")

            delivery_address = st.text_area("📍 Complete Delivery Address (with PIN Code)")
            act_cols = st.columns(2)
            if act_cols[0].button("⬅️ Edit Items", use_container_width=True):
                st.session_stat
