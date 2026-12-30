import streamlit as st
import pandas as pd
import requests
import random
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

    .block-container {
        max-width: 540px !important;
        padding-top: 1rem !important;
        padding-bottom: 5rem !important;
    }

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

    .receipt-box {
        background: #FFFFFF;
        border-radius: 16px;
        padding: 18px;
        border: 1.5px dashed #C89D54;
        margin-top: 12px;
        margin-bottom: 16px;
    }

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

                raw_price = row[price_col] if price_col else meta["default_price"]
                try:
                    clean_price = float(str(raw_price).replace("₹", "").replace("Rs.", "").replace("Rs", "").replace(",", "").strip())
                except Exception:
                    clean_price = meta["default_price"]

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
    try:
        api_url = st.secrets.get("WHATSAPP_API_URL", "")
        api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        api_url, api_token = "", ""

    if not api_url or not api_token:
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

    try:
        owner_group_id = st.secrets.get("OWNER_WHATSAPP_GROUP_ID", "1203630000000000@g.us")
    except Exception:
        owner_group_id = "1203630000000000@g.us"

    owner_group_msg = (
        f"🚨 *NEW ORDER RECEIVED — #{order_id}*\n\n"
        f"👤 *Customer:* {cust_name}\n"
        f"📱 *WhatsApp:* +{cust_phone}\n"
        f"📍 *Address:*
