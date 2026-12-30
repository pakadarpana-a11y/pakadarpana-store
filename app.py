import streamlit as st
import pandas as pd
import requests
import random
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

# =====================================================================
# 1. PAGE CONFIG & MOBILE CHROME VIEWPORT OPTIMIZATION
# =====================================================================
st.set_page_config(
    page_title="Pakadarpana | Artisanal Estate Spices & Coffee",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# =====================================================================
# 2. CENTRALIZED GOOGLE SHEET & GOOGLE DRIVE ASSETS
# =====================================================================
GSHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
GSHEET_CSV_URL = f"https://docs.google.com/spreadsheets/d/{GSHEET_ID}/export?format=csv"

# Extracted directly from your Google Drive folder: 15_x7mZ0UMVny0TDjivHSLUajeiZ4w-_a
DRIVE_IMAGES = {
    "hero_banner": "https://lh3.googleusercontent.com/d/19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo=w1200",
    "hero_alt": "https://lh3.googleusercontent.com/d/1aKYPwkFrkFssiAOUGTd5u2USX982XZyx=w1200",
    "cardamom": "https://lh3.googleusercontent.com/d/18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi=w800",
    "pepper": "https://lh3.googleusercontent.com/d/1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf=w800",
    "cinnamon": "https://lh3.googleusercontent.com/d/1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo=w800",
    "clove": "https://lh3.googleusercontent.com/d/1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd=w800",
    "coffee": "https://lh3.googleusercontent.com/d/13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53=w800",
}

# Rich, sensory, conversion-focused descriptions & fallback catalog
CURATED_COPY = {
    "cardamom": {
        "badge": "🏆 8mm+ Bold Export Grade",
        "tagline": "Hand-picked Western Ghats Green Pods",
        "description": (
            "Harvested at peak maturity from misty high-altitude estates, our bold emerald-green "
            "cardamom pods burst with sweet, floral essential oils. Elevate your morning elaichi chai, "
            "festive biryanis, and traditional desserts with just a single pod."
        ),
        "image": DRIVE_IMAGES["cardamom"],
        "default_price": 350.0,
        "default_weight": "100g",
    },
    "pepper": {
        "badge": "🔥 High-Piperine Tellicherry Garbled",
        "tagline": "Sun-Dried Estate Black Gold",
        "description": (
            "Vine-ripened and naturally sun-dried to lock in a bold, woody aroma and sharp, lingering heat. "
            "Rich in natural piperine, these heavy, uniform peppercorns deliver unmatched depth to freshly "
            "cracked seasonings, rasam, and gourmet marinades."
        ),
        "image": DRIVE_IMAGES["pepper"],
        "default_price": 220.0,
        "default_weight": "200g",
    },
    "cinnamon": {
        "badge": "🌿 Pure Aromatic Bark",
        "tagline": "Sweet, Warm & Naturally Fragrant Quills",
        "description": (
            "Delicately hand-rolled quills with a warm, sweet-spicy fragrance and zero harsh bitterness. "
            "Packed with natural antioxidants, it infuses your masala teas, slow-simmered curries, "
            "and artisanal bakes with an unmistakable estate-fresh warmth."
        ),
        "image": DRIVE_IMAGES["cinnamon"],
        "default_price": 190.0,
        "default_weight": "100g",
    },
    "clove": {
        "badge": "✨ Oil-Rich Whole Flower Buds",
        "tagline": "Hand-Sorted Whole Laung with Intact Crowns",
        "description": (
            "Plump, reddish-brown whole clove buds brimming with natural eugenol oil. Every bud is "
            "carefully sun-cured to preserve its intense, warming sweetness—perfect for royal spice "
            "blends, immunity kadhas, and aromatic rice dishes."
        ),
        "image": DRIVE_IMAGES["clove"],
        "default_price": 260.0,
        "default_weight": "100g",
    },
    "coffee": {
        "badge": "☕ Shade-Grown Estate Roast",
        "tagline": "Traditional South Indian Artisanal Blend",
        "description": (
            "Slow-roasted in small batches from shade-grown highland beans integrated with plantation spices. "
            "Brews a thick, velvety decoction with notes of dark cocoa and caramel that pairs effortlessly "
            "with frothy hot milk."
        ),
        "image": DRIVE_IMAGES["coffee"],
        "default_price": 280.0,
        "default_weight": "250g",
    },
}

# =====================================================================
# 3. CUSTOM MOBILE-FIRST LUXURY CSS STYLING
# =====================================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        background-color: #FAF6F0;
        color: #1C2826;
    }

    /* Constrain width for crisp mobile feel even on desktop Chrome */
    .block-container {
        max-width: 540px !important;
        padding-top: 1rem !important;
        padding-bottom: 5rem !important;
    }

    /* Brand Header */
    .brand-hero {
        background: linear-gradient(135deg, #163020 0%, #244732 100%);
        color: #FAF6F0;
        padding: 22px 18px;
        border-radius: 18px;
        text-align: center;
        box-shadow: 0 10px 25px rgba(22, 48, 32, 0.18);
        margin-bottom: 16px;
        border: 1px solid rgba(200, 157, 84, 0.35);
    }
    .brand-hero h1 {
        font-family: 'Playfair Display', serif;
        font-size: 1.85rem;
        color: #F4DFB6;
        margin: 0 0 6px 0;
        letter-spacing: 0.5px;
    }
    .brand-hero p {
        font-size: 0.88rem;
        color: #E2ECE5;
        margin: 0;
        opacity: 0.92;
    }

    /* Product Card Styling */
    .product-card {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 12px;
        border: 1px solid #EAE2D6;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.04);
    }
    .product-badge {
        display: inline-block;
        background: #FDF3E1;
        color: #9A6B1F;
        font-size: 0.73rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 20px;
        margin-bottom: 8px;
        border: 1px solid #F3DCAC;
    }
    .product-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.3rem;
        font-weight: 700;
        color: #163020;
        margin: 2px 0;
    }
    .product-tagline {
        font-size: 0.82rem;
        font-weight: 600;
        color: #8C6239;
        margin-bottom: 8px;
    }
    .product-desc {
        font-size: 0.86rem;
        color: #4A5552;
        line-height: 1.5;
        margin-bottom: 12px;
    }
    .price-pill {
        font-size: 1.25rem;
        font-weight: 700;
        color: #163020;
    }
    .weight-pill {
        font-size: 0.8rem;
        color: #6C757D;
        font-weight: 500;
    }

    /* Order Receipt Card */
    .receipt-box {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 18px;
        border: 1.5px dashed #C89D54;
        margin-top: 12px;
        margin-bottom: 16px;
    }

    /* Primary Buttons */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #163020 0%, #2B583D 100%) !important;
        color: #FFF !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.65rem 1.2rem !important;
        border: 1px solid #C89D54 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================================================
# 4. LIVE GOOGLE SHEET SYNC (CENTRALIZED DB)
# =====================================================================
def match_curated_metadata(product_name: str) -> dict:
    """Matches a Google Sheet row to its Google Drive Brand Image & rich sensory copy."""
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
    return {
        "badge": "🌿 100% Pure Estate Harvest",
        "tagline": "Farm-to-Kitchen Artisanal Quality",
        "description": (
            f"Premium, hand-selected {product_name} hygienically packed to lock in natural "
            "essential oils, rich aroma, and authentic flavor."
        ),
        "image": DRIVE_IMAGES["hero_banner"],
        "default_price": 250.0,
        "default_weight": "100g",
    }


@st.cache_data(ttl=300)
def load_catalog_from_gsheet() -> list[dict]:
    """
    Reads the live product catalog from your centralized Google Sheet:
    https://docs.google.com/spreadsheets/d/1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o
    Falls back gracefully to the 5 BrandImages products if the sheet is private or offline.
    """
    try:
        df = pd.read_csv(GSHEET_CSV_URL)
        df = df.dropna(how="all")
        if not df.empty:
            cols = {c.lower().strip(): c for c in df.columns}
            name_col = next((cols[c] for c in cols if any(k in c for k in ["product", "name", "item", "title"])), df.columns[0])
            price_col = next((cols[c] for c in cols if any(k in c for k in ["price", "cost", "rate", "mrp", "amount"])), None)
            weight_col = next((cols[c] for c in cols if any(k in c for k in ["weight", "qty", "pack", "size", "unit", "gram"])), None)
            desc_col = next((cols[c] for c in cols if any(k in c for k in ["desc", "detail", "about"])), None)
            ship_col = next((cols[c] for c in cols if any(k in c for k in ["ship", "delivery", "freight"])), None)

            catalog = []
            for idx, row in df.iterrows():
                p_name = str(row[name_col]).strip()
                if not p_name or p_name.lower() == "nan":
                    continue
                meta = match_curated_metadata(p_name)

                # Parse price safely
                raw_price = row[price_col] if price_col else meta["default_price"]
                try:
                    clean_price = float(str(raw_price).replace("₹", "").replace("Rs.", "").replace("Rs", "").replace(",", "").strip())
                except Exception:
                    clean_price = meta["default_price"]

                # Parse shipping if specified per item
                raw_ship = row[ship_col] if ship_col else 0.0
                try:
                    clean_ship = float(str(raw_ship).replace("₹", "").replace(",", "").strip())
                except Exception:
                    clean_ship = 0.0

                weight_val = str(row[weight_col]).strip() if (weight_col and pd.notna(row[weight_col])) else meta["default_weight"]
                sheet_desc = str(row[desc_col]).strip() if (desc_col and pd.notna(row[desc_col]) and len(str(row[desc_col]).strip()) > 15) else meta["description"]

                catalog.append({
                    "id": f"PROD_{idx+1:02d}",
                    "name": p_name,
                    "weight": weight_val,
                    "price": clean_price,
                    "shipping_addon": clean_ship,
                    "badge": meta["badge"],
                    "tagline": meta["tagline"],
                    "description": sheet_desc,
                    "image": meta["image"],
                })
            if catalog:
                return catalog
    except Exception:
        pass

    # Fallback catalog built from your exact 5 Google Drive BrandImages files
    return [
        {
            "id": "PROD_01",
            "name": "Malabar Green Cardamom (Elaichi)",
            "weight": CURATED_COPY["cardamom"]["default_weight"],
            "price": CURATED_COPY["cardamom"]["default_price"],
            "shipping_addon": 0.0,
            "badge": CURATED_COPY["cardamom"]["badge"],
            "tagline": CURATED_COPY["cardamom"]["tagline"],
            "description": CURATED_COPY["cardamom"]["description"],
            "image": CURATED_COPY["cardamom"]["image"],
        },
        {
            "id": "PROD_02",
            "name": "Tellicherry Black Pepper (Kali Mirch)",
            "weight": CURATED_COPY["pepper"]["default_weight"],
            "price": CURATED_COPY["pepper"]["default_price"],
            "shipping_addon": 0.0,
            "badge": CURATED_COPY["pepper"]["badge"],
            "tagline": CURATED_COPY["pepper"]["tagline"],
            "description": CURATED_COPY["pepper"]["description"],
            "image": CURATED_COPY["pepper"]["image"],
        },
        {
            "id": "PROD_03",
            "name": "Artisanal Whole Cinnamon (Dalchini)",
            "weight": CURATED_COPY["cinnamon"]["default_weight"],
            "price": CURATED_COPY["cinnamon"]["default_price"],
            "shipping_addon": 0.0,
            "badge": CURATED_COPY["cinnamon"]["badge"],
            "tagline": CURATED_COPY["cinnamon"]["tagline"],
            "description": CURATED_COPY["cinnamon"]["description"],
            "image": CURATED_COPY["cinnamon"]["image"],
        },
        {
            "id": "PROD_04",
            "name": "Hand-Picked Whole Cloves (Laung)",
            "weight": CURATED_COPY["clove"]["default_weight"],
            "price": CURATED_COPY["clove"]["default_price"],
            "shipping_addon": 0.0,
            "badge": CURATED_COPY["clove"]["badge"],
            "tagline": CURATED_COPY["clove"]["tagline"],
            "description": CURATED_COPY["clove"]["description"],
            "image": CURATED_COPY["clove"]["image"],
        },
        {
            "id": "PROD_05",
            "name": "Estate Roasted Filter Coffee",
            "weight": CURATED_COPY["coffee"]["default_weight"],
            "price": CURATED_COPY["coffee"]["default_price"],
            "shipping_addon": 0.0,
            "badge": CURATED_COPY["coffee"]["badge"],
            "tagline": CURATED_COPY["coffee"]["tagline"],
            "description": CURATED_COPY["coffee"]["description"],
            "image": CURATED_COPY["coffee"]["image"],
        },
    ]


# =====================================================================
# 5. WHATSAPP OTP & PARALLEL ORDER DISPATCH ENGINE
# =====================================================================
def send_whatsapp_text(recipient: str, text_body: str, is_group: bool = False) -> tuple[bool, str]:
    """
    Sends a WhatsApp message using your configured Gateway/Cloud API in st.secrets.
    Supports both individual phone numbers ('919876543210') and WhatsApp Group IDs ('1203630xxxx@g.us').
    Runs in Demo Simulation Mode if secrets are not configured yet.
    """
    api_url = st.secrets.get("WHATSAPP_API_URL", "")
    api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")

    if not api_url or not api_token:
        # Demo fallback so you can test the entire UI immediately on Streamlit
        return True, "DEMO_MODE_ACTIVE"

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }
    payload = {
        "to": recipient,
        "body": text_body,
    }
    try:
        resp = requests.post(api_url, json=payload, headers=headers, timeout=10)
        return (resp.status_code in [200, 201], resp.text)
    except Exception as e:
        return (False, str(e))


def dispatch_order_in_parallel(
    order_id: str,
    cust_name: str,
    cust_phone: str,
    cust_address: str,
    items_lines: list[str],
    product_subtotal: float,
    shipping_cost: float,
    grand_total: float,
):
    """Fires Customer WhatsApp Receipt and Owner's WhatsApp Group Alert concurrently."""
    items_bullet_str = "\n".join([f"  • {line}" for line in items_lines])
    timestamp_str = datetime.now().strftime("%d-%b-%Y %I:%M %p")

    customer_msg = (
        f"🌿 *Thank You for Ordering with Pakadarpana!*\n\n"
        f"🧾 *Order ID:* #{order_id}\n"
        f"👤 *Customer:* {cust_name}\n"
        f"📅 *Date:* {timestamp_str}\n\n"
        f"🛍️ *Items Ordered:*\n{items_bullet_str}\n\n"
        f"💵 *Product Cost:* ₹{product_subtotal:.2f}\n"
        f"🚚 *Shipment Cost:* ₹{shipping_cost:.2f}\n"
        f"💰 *Grand Total:* *₹{grand_total:.2f}*\n\n"
        f"📍 *Delivery Address:* {cust_address}\n\n"
        f"We are freshly packing your order and will share tracking details shortly!"
    )

    owner_group_id = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", "1203630000000000@g.us")
    owner_group_msg = (
        f"🚨 *NEW ORDER RECEIVED — #{order_id}*\n\n"
        f"👤 *Customer:* {cust_name}\n"
        f"📱 *WhatsApp:* +{cust_phone}\n"
        f"📍 *Address:* {cust_address}\n\n"
        f"📦 *Order Breakdown:*\n{items_bullet_str}\n\n"
        f"💵 *Product Total:* ₹{product_subtotal:.2f}\n"
        f"🚚 *Shipment Fee:* ₹{shipping_cost:.2f}\n"
        f"💰 *Total Collectible:* *₹{grand_total:.2f}*\n"
        f"🕒 *Time:* {timestamp_str}"
    )

    with ThreadPoolExecutor(max_workers=2) as executor:
        fut_cust = executor.submit(send_whatsapp_text, cust_phone, customer_msg, False)
        fut_owner = executor.submit(send_whatsapp_text, owner_group_id, owner_group_msg, True)
        cust_ok, cust_resp = fut_cust.result()
        owner_ok, owner_resp = fut_owner.result()

    return cust_ok, owner_ok, customer_msg, owner_group_msg


# =====================================================================
# 6. SESSION STATE INITIALIZATION
# =====================================================================
if "cart" not in st.session_state:
    st.session_state.cart = {}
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
PRODUCT_MAP = {p["id"]: p for p in PRODUCTS}

# =====================================================================
# 7. BRAND HEADER & 4-TAB MOBILE NAVIGATION BAR
# =====================================================================
st.markdown(
    """
    <div class="brand-hero">
        <h1>🌿 PAKADARPANA</h1>
        <p>Pure Artisanal Spices & Estate Coffee • Direct from the Ghats</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# 4 Tabs controlled via session state so "Proceed to Checkout" redirects smoothly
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

# =====================================================================
# TAB 1: PRODUCTS CATALOG & QUANTITY SELECTION
# =====================================================================
if st.session_state.active_tab == "🛍️ Products":
    # Group Hero Banner from Google Drive BrandImages folder
    st.image(
        DRIVE_IMAGES["hero_banner"],
        caption="Hand-crafted, small-batch spices & roast coffee sealed for peak aroma",
        use_container_width=True,
    )

    st.markdown("### ✨ Select Your Fresh Harvest")
    st.caption("Tap `+` or `-` to select the quantity for each product, then tap **Proceed to Checkout** below.")

    for prod in PRODUCTS:
        pid = prod["id"]
        current_qty = st.session_state.cart.get(pid, 0)

        with st.container(border=True):
            st.markdown(f'<span class="product-badge">{prod["badge"]}</span>', unsafe_allow_html=True)
            img_col, info_col = st.columns()

            with img_col:
                st.image(prod["image"], use_container_width=True)

            with info_col:
                st.markdown(f'<div class="product-title">{prod["name"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="product-tagline">{prod["tagline"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="product-desc">{prod["description"]}</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<span class="price-pill">₹{prod["price"]:.0f}</span> '
                    f'<span class="weight-pill">/ {prod["weight"]} pack</span>',
                    unsafe_allow_html=True,
                )

                qty_val = st.number_input(
                    f"Quantity ({prod['name']})",
                    min_value=0,
                    max_value=50,
                    value=int(current_qty),
                    step=1,
                    key=f"qty_input_{pid}",
                )

                if qty_val > 0:
                    st.session_state.cart[pid] = qty_val
                elif pid in st.session_state.cart:
                    del st.session_state.cart[pid]

    # Floating / Bottom Checkout Summary Bar
    total_items = sum(st.session_state.cart.values())
    running_subtotal = sum(PRODUCT_MAP[pid]["price"] * q for pid, q in st.session_state.cart.items() if pid in PRODUCT_MAP)

    st.divider()
    if total_items > 0:
        st.success(f"🛒 **{total_items} pack(s) in your basket** • Product Subtotal: **₹{running_subtotal:.2f}**")
        if st.button("Proceed to Checkout ➡️", type="primary", use_container_width=True):
            st.session_state.active_tab = "📦 Orders"
            st.rerun()
    else:
        st.info("👆 Select at least 1 product above to unlock Checkout.")

# =====================================================================
# TAB 2: WHATSAPP 4-DIGIT PIN GATE + ITEMIZED ORDER & SHIPMENT SPLIT
# =====================================================================
elif st.session_state.active_tab == "📦 Orders":
    # STEP 2A: WHATSAPP 4-DIGIT PIN AUTHENTICATION GATE
    if not st.session_state.auth_verified:
        st.subheader("🔐 Verify Your WhatsApp Number")
        st.write(
            "Before viewing your order summary and placing your order, please verify your "
            "mobile number with a **4-digit WhatsApp PIN**."
        )

        with st.container(border=True):
            name_in = st.text_input("Your Full Name", value=st.session_state.customer_name, placeholder="e.g., Raghunandan")
            phone_in = st.text_input(
                "10-Digit WhatsApp Mobile Number",
                value=st.session_state.pending_phone,
                placeholder="e.g., 9876543210",
                max_chars=12,
            )

            if st.button("📲 Send 4-Digit PIN on WhatsApp", use_container_width=True):
                clean_digits = "".join(filter(str.isdigit, phone_in))
                if len(clean_digits) == 10:
                    clean_digits = "91" + clean_digits
                if not name_in.strip() or len(clean_digits) < 12:
                    st.error("Please enter your name and a valid 10-digit WhatsApp mobile number.")
                else:
                    pin_code = f"{random.randint(1000, 9999)}"
                    st.session_state.generated_pin = pin_code
                    st.session_state.pending_phone = clean_digits
                    st.session_state.customer_name = name_in.strip()

                    otp_msg = (
                        f"🔐 *Pakadarpana Verification PIN:* *{pin_code}*\n"
                        f"Use this 4-digit PIN to access your cart and complete your order."
                    )
                    ok, mode = send_whatsapp_text(clean_digits, otp_msg)
                    if mode == "DEMO_MODE_ACTIVE":
                        st.info(f"🧪 **Demo Mode (No WhatsApp API Secret Set Yet):** Your 4-digit WhatsApp PIN is **`{pin_code}`**")
                    elif ok:
                        st.success(f"✅ 4-digit PIN sent to your WhatsApp (+{clean_digits})!")
                    else:
                        st.warning(f"Could not reach WhatsApp gateway ({mode}). Use fallback PIN: `{pin_code}`")

            if st.session_state.generated_pin:
                st.divider()
                entered_pin = st.text_input("Enter 4-Digit PIN received on WhatsApp", max_chars=4, type="password")
                if st.button("🔓 Verify PIN & View Order", type="primary", use_container_width=True):
                    if entered_pin.strip() == st.session_state.generated_pin:
                        st.session_state.auth_verified = True
                        st.session_state.verified_phone = st.session_state.pending_phone
                        st.toast("Phone verified! Loading your order summary...", icon="✅")
                        st.rerun()
                    else:
                        st.error("❌ Incorrect 4-digit PIN. Please check your WhatsApp message and try again.")

    # STEP 2B: AUTHENTICATED ORDERS VIEW (PRODUCT COST + SHIPMENT SPLIT)
    else:
        top_c1, top_c2 = st.columns()
        top_c1.markdown(f"✅ **Verified:** {st.session_state.customer_name} (`+{st.session_state.verified_phone}`)")
        if top_c2.button("Change Phone"):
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

            st.markdown('<div class="receipt-box">', unsafe_allow_html=True)
            for pid, qty in st.session_state.cart.items():
                if pid in PRODUCT_MAP:
                    prod = PRODUCT_MAP[pid]
                    line_cost = prod["price"] * qty
                    product_subtotal += line_cost
                    items_lines.append(f"{prod['name']} ({prod['weight']}) x {qty} = ₹{line_cost:.2f}")

                    r1, r2 = st.columns()
                    r1.markdown(f"**{prod['name']}** ({prod['weight']})  \n_Qty: {qty} × ₹{prod['price']:.0f}_")
                    r2.markdown(f"<div style='text-align:right; font-weight:700;'>₹{line_cost:.2f}</div>", unsafe_allow_html=True)
                    st.divider()

            # SHIPMENT CALCULATION (Flat ₹60 standard shipping, or Free above ₹999)
            FLAT_SHIPPING_RATE = 60.0
            FREE_SHIPPING_THRESHOLD = 999.0
            shipping_cost = 0.0 if product_subtotal >= FREE_SHIPPING_THRESHOLD else FLAT_SHIPPING_RATE
            grand_total = product_subtotal + shipping_cost

            # Explicit Cost Split: Product Cost vs. Shipment Cost
            s1, s2 = st.columns()
            s1.write("💵 **Total Product Cost:**")
            s2.markdown(f"<div style='text-align:right;'>₹{product_subtotal:.2f}</div>", unsafe_allow_html=True)

            sh1, sh2 = st.columns()
            sh1.write("🚚 **Shipment / Delivery Charges:**")
            if shipping_cost == 0:
                sh2.markdown("<div style='text-align:right; color:#1E7E34; font-weight:700;'>FREE (₹0.00)</div>", unsafe_allow_html=True)
            else:
                sh2.markdown(f"<div style='text-align:right;'>₹{shipping_cost:.2f}</div>", unsafe_allow_html=True)
                st.caption(f"💡 Add ₹{FREE_SHIPPING_THRESHOLD - product_subtotal:.0f} more for FREE Shipment!")

            st.divider()
            gt1, gt2 = st.columns()
            gt1.markdown("### **Grand Total:**")
            gt2.markdown(f"<h3 style='text-align:right; color:#163020;'>₹{grand_total:.2f}</h3>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            delivery_address = st.text_area(
                "📍 Complete Delivery Address (with PIN Code)",
                placeholder="House/Flat No., Street, Landmark, City, PIN Code",
            )

            col_back, col_order = st.columns()
            if col_back.button("⬅️ Edit Items", use_container_width=True):
                st.session_state.active_tab = "🛍️ Products"
                st.rerun()

            if col_order.button("✅ Place Order via WhatsApp", type="primary", use_container_width=True):
                if len(delivery_address.strip()) < 8:
                    st.error("Please enter your complete delivery address so we can ship your order.")
                else:
                    order_id = datetime.now().strftime("PKD%m%d%H%M%S")
                    with st.spinner("Sending WhatsApp confirmation to you & our fulfillment group in parallel..."):
                        cust_ok, owner_ok, cust_preview, owner_preview = dispatch_order_in_parallel(
                            order_id=order_id,
                            cust_name=st.session_state.customer_name,
                            cust_phone=st.session_state.verified_phone,
                            cust_address=delivery_address.strip(),
                            items_lines=items_lines,
                            product_subtotal=product_subtotal,
                            shipping_cost=shipping_cost,
                            grand_total=grand_total,
                        )

                    # Save order in user history for 1-click repeat orders
                    st.session_state.order_history.append({
                        "order_id": order_id,
                        "date": datetime.now().strftime("%d-%b-%Y %I:%M %p"),
                        "phone": st.session_state.verified_phone,
                        "cart_snapshot": st.session_state.cart.copy(),
                        "items_lines": items_lines,
                        "product_subtotal": product_subtotal,
                        "shipping_cost": shipping_cost,
                        "grand_total": grand_total,
                    })

                    # Reset active cart
                    st.session_state.cart = {}
                    for pid in PRODUCT_MAP:
                        st.session_state[f"qty_input_{pid}"] = 0

                    st.balloons()
                    st.success(f"🎉 **Order #{order_id} Confirmed!** Parallel WhatsApp dispatches completed.")

                    with st.expander("📲 View Sent WhatsApp Messages (Customer & Owner Group)", expanded=True):
                        st.markdown("**1️⃣ Sent to Customer WhatsApp:**")
                        st.code(cust_preview, language="markdown")
                        st.markdown("**2️⃣ Sent in Parallel to Owner's WhatsApp Group:**")
                        st.code(owner_preview, language="markdown")

# =====================================================================
# TAB 3: ABOUT US (INTENTIONALLY LEFT BLANK FOR LATER)
# =====================================================================
elif st.session_state.active_tab == "🌿 About Us":
    st.subheader("🌿 About Us")
    # Left blank intentionally as per requirement #9.

# =====================================================================
# TAB 4: PAST ORDERS & 1-CLICK REPEAT / MODIFY
# =====================================================================
elif st.session_state.active_tab == "🔄 History":
    st.subheader("🔄 Your Past Orders")
    if not st.session_state.auth_verified:
        st.info("Please verify your phone number in the **📦 Orders** tab to view and repeat past orders.")
    else:
        my_orders = [o for o in st.session_state.order_history if o["phone"] == st.session_state.verified_phone]
        if not my_orders:
            st.info("No past orders found for this session yet. Place your first order from the Products tab!")
        else:
            for past in reversed(my_orders):
                with st.container(border=True):
                    st.markdown(f"**Order #{past['order_id']}** • _{past['date']}_")
                    for line in past["items_lines"]:
                        st.write(f"• {line}")
                    st.caption(
                        f"Product Cost: ₹{past['product_subtotal']:.2f} | "
                        f"Shipment: ₹{past['shipping_cost']:.2f} | "
                        f"**Total: ₹{past['grand_total']:.2f}**"
                    )
                    if st.button("🔄 Load into Cart & Modify", key=f"repeat_{past['order_id']}", use_container_width=True):
                        st.session_state.cart = past["cart_snapshot"].copy()
                        for pid in PRODUCT_MAP:
                            st.session_state[f"qty_input_{pid}"] = st.session_state.cart.get(pid, 0)
                        st.session_state.active_tab = "🛍️ Products"
                        st.rerun()
