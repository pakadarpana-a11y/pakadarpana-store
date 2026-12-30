import streamlit as st
import pandas as pd
import requests
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

st.set_page_config(
    page_title="Pakadarpana | Spices & Coffee",
    page_icon="🌿",
    layout="centered",
)

GSHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
GSHEET_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    + GSHEET_ID
    + "/export?format=csv"
)
CDN = "https://lh3.googleusercontent.com/d/"

DRIVE_IMAGES = dict(
    hero=CDN + "19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo=w1200",
    cardamom=CDN + "18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi=w800",
    pepper=CDN + "1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf=w800",
    cinnamon=CDN + "1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo=w800",
    clove=CDN + "1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd=w800",
    coffee=CDN + "13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53=w800",
)

CURATED_COPY = dict(
    cardamom=dict(
        badge="🏆 8mm+ Bold Export Grade",
        tagline="Hand-picked Western Ghats Green Pods",
        description=(
            "Harvested at peak maturity from misty estates, "
            "our bold emerald-green cardamom pods burst with "
            "sweet, floral essential oils."
        ),
        image=DRIVE_IMAGES["cardamom"],
        default_price=350.0,
        default_weight="100g",
    ),
    pepper=dict(
        badge="🔥 High-Piperine Tellicherry",
        tagline="Sun-Dried Estate Black Gold",
        description=(
            "Vine-ripened and naturally sun-dried to lock in "
            "a bold, woody aroma and sharp, lingering heat. "
            "Rich in natural piperine."
        ),
        image=DRIVE_IMAGES["pepper"],
        default_price=220.0,
        default_weight="200g",
    ),
    cinnamon=dict(
        badge="🌿 Pure Aromatic Bark",
        tagline="Sweet, Warm & Fragrant Quills",
        description=(
            "Delicately hand-rolled quills with a warm, "
            "sweet-spicy fragrance and zero harsh bitterness. "
            "Infuses masala teas and curries."
        ),
        image=DRIVE_IMAGES["cinnamon"],
        default_price=190.0,
        default_weight="100g",
    ),
    clove=dict(
        badge="✨ Oil-Rich Whole Buds",
        tagline="Hand-Sorted Whole Laung",
        description=(
            "Plump, reddish-brown whole clove buds brimming "
            "with natural eugenol oil. Sun-cured to preserve "
            "intense warming sweetness."
        ),
        image=DRIVE_IMAGES["clove"],
        default_price=260.0,
        default_weight="100g",
    ),
    coffee=dict(
        badge="☕ Shade-Grown Estate Roast",
        tagline="South Indian Artisanal Blend",
        description=(
            "Slow-roasted in small batches from highland "
            "beans. Brews a thick, velvety decoction with "
            "notes of dark cocoa and caramel."
        ),
        image=DRIVE_IMAGES["coffee"],
        default_price=280.0,
        default_weight="250g",
    ),
)


def match_curated_metadata(product_name: str) -> dict:
    name_low = product_name.lower()
    for key, meta in CURATED_COPY.items():
        if key in name_low:
            return meta
    if "elachi" in name_low or "elaichi" in name_low:
        return CURATED_COPY["cardamom"]
    if "laung" in name_low:
        return CURATED_COPY["clove"]
    if "dalchini" in name_low:
        return CURATED_COPY["cinnamon"]
    if "kali mirch" in name_low:
        return CURATED_COPY["pepper"]
    return dict(
        badge="🌿 100% Pure Estate Harvest",
        tagline="Farm-to-Kitchen Artisanal Quality",
        description=(
            "Premium, hand-selected "
            + product_name
            + " hygienically packed for peak aroma."
        ),
        image=DRIVE_IMAGES["hero"],
        default_price=250.0,
        default_weight="100g",
    )


def clean_num(val, fallback=0.0):
    try:
        s = str(val).replace("₹", "").replace("Rs.", "")
        s = s.replace("Rs", "").replace(",", "").strip()
        return float(s)
    except Exception:
        return fallback


@st.cache_data(ttl=300)
def load_catalog_from_gsheet() -> list:
    try:
        df = pd.read_csv(GSHEET_CSV_URL).dropna(how="all")
        if not df.empty:
            cols = [(c.lower().strip(), c) for c in df.columns]
            name_col = df.columns[0]
            price_col = None
            weight_col = None
            desc_col = None

            for c_low, orig in cols:
                if any(
                    k in c_low
                    for k in ["product", "name", "item", "title"]
                ):
                    name_col = orig
                if (
                    any(
                        k in c_low
                        for k in ["price", "cost", "rate", "mrp", "amount"]
                    )
                    and not price_col
                ):
                    price_col = orig
                if (
                    any(
                        k in c_low
                        for k in ["weight", "qty", "pack", "size", "unit"]
                    )
                    and not weight_col
                ):
                    weight_col = orig
                if (
                    any(k in c_low for k in ["desc", "detail", "about"])
                    and not desc_col
                ):
                    desc_col = orig

            catalog = []
            for idx, row in df.iterrows():
                p_name = str(row[name_col]).strip()
                if not p_name or p_name.lower() == "nan":
                    continue
                meta = match_curated_metadata(p_name)
                def_p = meta["default_price"]
                raw_p = row[price_col] if price_col else def_p
                clean_p = clean_num(raw_p, def_p)

                w_val = meta["default_weight"]
                if weight_col and pd.notna(row[weight_col]):
                    w_val = str(row[weight_col]).strip()

                s_desc = meta["description"]
                if desc_col and pd.notna(row[desc_col]):
                    cand = str(row[desc_col]).strip()
                    if len(cand) > 15:
                        s_desc = cand

                catalog.append(
                    dict(
                        id="PROD_" + str(idx + 1).zfill(2),
                        name=p_name,
                        weight=w_val,
                        price=clean_p,
                        badge=meta["badge"],
                        tagline=meta["tagline"],
                        description=s_desc,
                        image=meta["image"],
                    )
                )
            if catalog:
                return catalog
    except Exception:
        pass

    fallback_items = [
        ("PROD_01", "Malabar Green Cardamom", "cardamom"),
        ("PROD_02", "Tellicherry Black Pepper", "pepper"),
        ("PROD_03", "Artisanal Whole Cinnamon", "cinnamon"),
        ("PROD_04", "Hand-Picked Whole Cloves", "clove"),
        ("PROD_05", "Estate Roasted Filter Coffee", "coffee"),
    ]
    out = []
    for pid, title, key in fallback_items:
        m = CURATED_COPY[key]
        out.append(
            dict(
                id=pid,
                name=title,
                weight=m["default_weight"],
                price=m["default_price"],
                badge=m["badge"],
                tagline=m["tagline"],
                description=m["description"],
                image=m["image"],
            )
        )
    return out


def send_whatsapp_text(recipient: str, text_body: str):
    try:
        api_url = st.secrets.get("WHATSAPP_API_URL", "")
        api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        api_url, api_token = "", ""
    if not api_url or not api_token:
        return True, "DEMO_MODE_ACTIVE"
    req_headers = dict(
        [
            ("Authorization", "Bearer " + str(api_token)),
            ("Content-Type", "application/json"),
        ]
    )
    req_payload = dict(to=recipient, body=text_body)
    try:
        resp = requests.post(
            api_url, json=req_payload, headers=req_headers, timeout=10
        )
        return (resp.status_code in [200, 201], resp.text)
    except Exception as e:
        return (False, str(e))


def dispatch_order_in_parallel(
    order_id,
    cust_name,
    cust_phone,
    cust_address,
    items_lines,
    product_subtotal,
    shipping_cost,
    grand_total,
):
    bullets = "\n".join(["  • " + line for line in items_lines])
    ts = datetime.now().strftime("%d-%b-%Y %I:%M %p")
    c_lines = [
        "🌿 *Thank You for Ordering with Pakadarpana!*",
        "",
        "🧾 *Order ID:* #" + str(order_id),
        "👤 *Customer:* " + str(cust_name),
        "📅 *Date:* " + str(ts),
        "",
        "🛍️ *Items Ordered:*",
        bullets,
        "",
        "💵 *Product Cost:* ₹" + str(round(product_subtotal, 2)),
        "🚚 *Shipment Cost:* ₹" + str(round(shipping_cost, 2)),
        "💰 *Grand Total:* *₹" + str(round(grand_total, 2)) + "*",
        "",
        "📍 *Delivery Address:* " + str(cust_address),
        "",
        "We are freshly packing your order!",
    ]
    cust_msg = "\n".join(c_lines)
    try:
        grp_id = st.secrets.get(
            "OWNER_WHATSAPP_GROUP_ID", "1203630000000000@g.us"
        )
    except Exception:
        grp_id = "1203630000000000@g.us"
    o_lines = [
        "🚨 *NEW ORDER RECEIVED — #" + str(order_id) + "*",
        "",
        "👤 *Customer:* " + str(cust_name),
        "📱 *WhatsApp:* +" + str(cust_phone),
        "📍 *Address:* " + str(cust_address),
        "",
        "📦 *Order Breakdown:*",
        bullets,
        "",
        "💵 *Product Total:* ₹" + str(round(product_subtotal, 2)),
        "🚚 *Shipment Fee:* ₹" + str(round(shipping_cost, 2)),
        "💰 *Total Collectible:* *₹" + str(round(grand_total, 2)) + "*",
        "🕒 *Time:* " + str(ts),
    ]
    owner_msg = "\n".join(o_lines)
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

PRODUCTS = load_catalog_from_gsheet()
PRODUCT_MAP = dict((p["id"], p) for p in PRODUCTS)

st.markdown("## 🌿 PAKADARPANA")
st.caption("Pure Artisanal Spices & Estate Coffee • Direct from the Ghats")

TABS = ["🛍️ Products", "📦 Orders", "🌿 About Us", "🔄 History"]
selected_tab = st.segmented_control(
    "Navigation",
    options=TABS,
    default=st.session_state.active_tab,
    label_visibility="collapsed",
    key="nav_control",
)
if selected_tab and selected_tab != st.session_state.active_tab:
    st.session_state.active_tab = selected_tab
    st.rerun()

if st.session_state.active_tab == "🛍️ Products":
    st.image(
        DRIVE_IMAGES["hero"],
        caption="Hand-crafted spices & roast coffee",
        use_container_width=True,
    )
    st.markdown("### ✨ Select Your Fresh Harvest")
    st.caption("Select quantities below, then tap Proceed to Checkout.")

    for prod in PRODUCTS:
        pid = prod["id"]
        cur_qty = st.session_state.cart.get(pid, 0)
        with st.container(border=True):
            st.caption(prod["badge"])
            img_col, info_col = st.columns()
            with img_col:
                st.image(prod["image"], use_container_width=True)
            with info_col:
                st.markdown("#### " + prod["name"])
                st.caption(prod["tagline"])
                st.write(prod["description"])
                st.markdown(
                    "**₹"
                    + str(int(prod["price"]))
                    + "** / "
                    + prod["weight"]
                    + " pack"
                )
                qty_val = st.number_input(
                    "Qty (" + prod["name"] + ")",
                    min_value=0,
                    max_value=50,
                    value=int(cur_qty),
                    step=1
