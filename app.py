import streamlit as st
import requests
import random
import json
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
    c1["name"] = "Chikmagalur Filter Coffee"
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
    try:
        r = requests.get(w_url, params=pld, timeout=15)
        ok = r.status_code == 200 and "SAVED_OK" in r.text
        return (ok, r.text)
    except Exception as e:
        return (False, str(e))

def load_orders_from_gsheet(phone_str):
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
    SEP = "--------------------------------"
    ts = datetime.now().strftime("%d %b %Y, %I:%M %p")
    one_addr = " ".join(str(ca).splitlines()).strip()
    full_addr = one_addr + " - PIN: " + str(cpin)

    inv_items = []
    idx_n = 1
    for l in lines:
        inv_items.append(str(idx_n) + ". " + l)
        idx_n = idx_n + 1
    items_block = NL.join(inv_items)

    sub_s = "Rs. " + str(int(round(sub)))
    if ship == 0:
        ship_s = "FREE (Rs. 0)"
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
    cp.append("*DELIVERY ADDRESS*")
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
    op.append("*SHIP TO*")
    op.append(full_addr)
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
if "last_confirmed_id" not in SS:
    SS.last_confirmed_id = ""
if "show_balloons" not in SS:
    SS.show_balloons = False

PRODUCTS = get_catalog()
SKU_MAP = build_sku_map(PRODUCTS)

st.title("🌿 PAKADARPANA")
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
    st.subheader("✨ Select Your Fresh Harvest")
    st.caption("Select blend and quantities below.")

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

                if prod["is_coffee"]:
                    bls = [b["label"] for b in prod["blends"]]
                    s_l = st.radio("Select Blend", bls)
                    s_b = None
                    for b in prod["blends"]:
                        if s_b is None or b["label"] == s_l:
                            s_b = b
                    sid = s_b["id"]
                    cq = int(SS.cart.get(sid, 0))
                    ps = str(int(s_b["price"]))
                    ws = s_b["weight"]
                    st.markdown("**Rs." + ps + "** / " + ws)
                    ql = "Qty (" + s_b["label"] + ")"
                    qk = "qty_" + sid
                    qv = st.number_input(ql, 0, 50, cq, key=qk)
                    if qv > 0:
                        SS.cart[sid] = qv
                    elif sid in SS.cart:
                        del SS.cart[sid]
                else:
                    sid = prod["id"]
                    cq = int(SS.cart.get(sid, 0))
                    ps = str(int(prod["price"]))
                    ws = prod["weight"]
                    st.markdown("**Rs." + ps + "** / " + ws)
                    qk = "qty_" + sid
                    qv = st.number_input("Qty", 0, 50, cq, key=qk)
                    if qv > 0:
                        SS.cart[sid] = qv
                    elif sid in SS.cart:
                        del SS.cart[sid]

    tot_i = sum(SS.cart.values())
    r_sub = 0.0
    for i, q in SS.cart.items():
        if i in SKU_MAP:
            r_sub = r_sub + (SKU_MAP[i]["price"] * q)
    st.divider()
    if tot_i > 0:
        SS.last_confirmed_id = ""
        bm = "🛒 " + str(tot_i) + " pack(s) • Rs."
        st.success(bm + str(round(r_sub, 2)))
        if st.button("Proceed to Checkout ➡️", type="primary"):
            SS.active_tab = "📦 Orders"
            st.rerun()
    else:
        st.info("👆 Select at least 1 product above.")

elif SS.active_tab == "📦 Orders":
    if not SS.auth_verified:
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
                    st.balloons()
                    SS.show_balloons = False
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
            i_lines = []
            tbl_rows = []
            tbl_rows.append("| Item | Qty x Rate | Amount |")
            tbl_rows.append("|:---|:---|:---|")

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
                    q_rate = str(qty) + " x Rs." + up
                    row_s = "| " + lp1 + " | " + q_rate + " | **Rs." + lcs + "** |"
                    tbl_rows.append(row_s)

            F_SHIP = 60.0
            F_TH = 999.0
            sh_c = 0.0 if p_sub >= F_TH else F_SHIP
            g_tot = p_sub + sh_c

            subs = str(int(round(p_sub)))
            shps = "FREE (Rs.0)" if sh_c == 0 else "Rs." + str(int(round(sh_c)))
            gts = str(int(round(g_tot)))

            tbl_rows.append("| *Product Subtotal* | | **Rs." + subs + "** |")
            tbl_rows.append("| *Shipping Charges* | | **" + shps + "** |")
            tbl_rows.append("| **GRAND TOTAL** | | **Rs." + gts + "** |")

            with st.container(border=True):
                st.markdown("**📦 Order Summary**")
                st.markdown(chr(10).join(tbl_rows))
                if sh_c > 0:
                    rem = int(F_TH - p_sub)
                    st.caption("💡 Add Rs." + str(rem) + " more for FREE Shipping!")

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
                        oid = datetime.now().strftime("PKD%m%d%H%M%S")
                        inf = dict(oid=oid, cname=v_n, cphone=v_p)
                        inf["caddr"] = clean_addr
                        inf["cpin"] = clean_pin
                        inf["lines"] = i_lines
                        inf["sub"] = p_sub
                        inf["ship"] = sh_c
                        inf["tot"] = g_tot
                        with st.spinner("Generating Invoice & Sending WhatsApp..."):
                            res = dispatch_order(inf)
                            ok_c, ok_o, c_pr, o_pr = res
                            rdt = datetime.now().strftime("%d-%b-%Y %I:%M %p")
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
                            SS.order_history.append(orec)
                            save_order_to_gsheet(orec)
                        SS.cart = dict()
                        for pid in SKU_MAP:
                            SS["qty_" + pid] = 0
                        SS.last_confirmed_id = oid
                        SS.show_balloons = True
                        st.rerun()

elif SS.active_tab == "🌿 About Us":
    st.subheader("🌿 About Us")

elif SS.active_tab == "🔄 History":
    st.subheader("🔄 Your Past Orders")
    if not SS.auth_verified:
        st.info("Verify phone in Orders tab to view history.")
    else:
        vp = SS.verified_phone
        if st.button("🔄 Sync History from Google Sheet"):
            cloud_o = load_orders_from_gsheet(vp)
            if cloud_o:
                existing_ids = [x["order_id"] for x in SS.order_history]
                for co in cloud_o:
                    if co["order_id"] not in existing_ids:
                        SS.order_history.append(co)
                st.toast("Synced with Google Sheet!", icon="✅")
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
