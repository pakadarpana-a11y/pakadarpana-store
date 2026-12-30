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
    initial_sidebar_state="collapsed",
)

GSHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
GSHEET_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/"
    + GSHEET_ID
    + "/export?format=csv"
)

CDN = "https://lh3.googleusercontent.com/d/"
DRIVE_IMAGES = {
    "hero": CDN + "19CBz2Na-n1yzq5SR3iKS9G6cOJiBijZo=w1200",
    "cardamom": CDN + "18h2H1qnAQXTYu6ARMzH4HI0J1L2XFqAi=w800",
    "pepper": CDN + "1i1tNJbDq4GNmUnMIcugblkv14rU-gmqf=w800",
    "cinnamon": CDN + "1vw3mJhK5JhJFkGBnABCA1RyZ-yd9FbDo=w800",
    "clove": CDN + "1KW8s_0GVe2ARpLQJYWGvL8nLkyLbhNrd=w800",
    "coffee": CDN + "13MRt6n4w5vfF2H9PDTcYQu3ZPdsInl53=w800",
}

CURATED_COPY = {
    "cardamom": {
        "badge": "🏆 8mm+ Bold Export Grade",
        "tagline": "Hand-picked Western Ghats Green Pods",
        "description": (
            "Harvested at peak maturity from misty estates, "
            "our bold emerald-green cardamom pods burst with "
            "sweet, floral essential oils for chai and desserts."
        ),
        "image": DRIVE_IMAGES["cardamom"],
        "default_price": 350.0,
        "default_weight": "100g",
    },
    "pepper": {
        "badge": "🔥 High-Piperine Tellicherry",
        "tagline": "Sun-Dried Estate Black Gold",
        "description": (
            "Vine-ripened and naturally sun-dried to lock in "
            "a bold, woody aroma and sharp, lingering heat. "
            "Rich in natural piperine for fresh seasonings."
        ),
        "image": DRIVE_IMAGES["pepper"],
        "default_price": 220.0,
        "default_weight": "200g",
    },
    "cinnamon": {
        "badge": "🌿 Pure Aromatic Bark",
        "tagline": "Sweet, Warm & Fragrant Quills",
        "description": (
            "Delicately hand-rolled quills with a warm, "
            "sweet-spicy fragrance and zero harsh bitterness. "
            "Infuses masala teas, curries, and bakes."
        ),
        "image": DRIVE_IMAGES["cinnamon"],
        "default_price": 190.0,
        "default_weight": "100g",
    },
    "clove": {
        "badge": "✨ Oil-Rich Whole Buds",
        "tagline": "Hand-Sorted Whole Laung",
        "description": (
            "Plump, reddish-brown whole clove buds brimming "
            "with natural eugenol oil. Sun-cured to preserve "
            "intense warming sweetness for spice blends."
        ),
        "image": DRIVE_IMAGES["clove"],
        "default_price": 260.0,
        "default_weight": "100g",
    },
    "coffee": {
        "badge": "☕ Shade-Grown Estate Roast",
        "tagline": "South Indian Artisanal Blend",
        "description": (
            "Slow-roasted in small batches from highland "
            "beans. Brews a thick, velvety decoction with "
            "notes of dark cocoa and caramel."
        ),
        "image": DRIVE_IMAGES["coffee"],
        "default_price": 280.0,
        "default_weight": "250g",
    },
}

CSS_LINES = [
    "<style>",
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Playfair+Display:wght@700&"
    "family=Plus+Jakarta+Sans:wght@400;600;700&display=swap');",
    "html, body, [class*='css'] {",
    "  font-family: 'Plus Jakarta Sans', sans-serif;",
    "  background-color: #FAF6F0;",
    "  color: #1C2826;",
    "}",
    ".block-container {",
    "  max-width: 540px !important;",
    "  padding-top: 1rem !important;",
    "  padding-bottom: 5rem !important;",
    "}",
    ".brand-hero {",
    "  background: linear-gradient(135deg, #163020, #244732);",
    "  color: #FAF6F0;",
    "  padding: 20px 16px;",
    "  border-radius: 16px;",
    "  text-align: center;",
    "  margin-bottom: 16px;",
    "  border: 1px solid #C89D54;",
    "}",
    ".brand-hero h1 {",
    "  font-family: 'Playfair Display', serif;",
    "  font-size: 1.8rem;",
    "  color: #F4DFB6;",
    "  margin: 0 0 6px 0;",
    "}",
    ".brand-hero p {",
    "  font-size: 0.88rem;",
    "  color: #E2ECE5;",
    "  margin: 0;",
    "}",
    ".product-badge {",
    "  display: inline-block;",
    "  background: #FDF3E1;",
    "  color: #9A6B1F;",
    "  font-size: 0.73rem;",
    "  font-weight: 700;",
    "  padding: 4px 10px;",
    "  border-radius: 20px;",
    "  margin-bottom: 8px;",
    "  border: 1px solid #F3DCAC;",
    "}",
    ".product-title {",
    "  font-family: 'Playfair Display', serif;",
    "  font-size: 1.25rem;",
    "  font-weight: 700;",
    "  color: #163020;",
    "  margin: 2px 0;",
    "}",
    ".product-tagline {",
    "  font-size: 0.82rem;",
    "  font-weight: 600;",
    "  color: #8C6239;",
    "  margin-bottom: 8px;",
    "}",
    ".product-desc {",
    "  font-size: 0.85rem;",
    "  color: #4A5552;",
    "  line-height: 1.45;",
    "  margin-bottom: 10px;",
    "}",
    ".price-pill {",
    "  font-size: 1.2rem;",
    "  font-weight: 700;",
    "  color: #163020;",
    "}",
    ".weight-pill {",
    "  font-size: 0.8rem;",
    "  color: #6C757D;",
    "}",
    "</style>",
]
st.markdown("\n".join(CSS_LINES), unsafe_allow_html=True)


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
            "Premium, hand-selected "
            + product_name
            + " hygienically packed for peak aroma."
        ),
        "image": DRIVE_IMAGES["hero"],
        "default_price": 250.0,
        "default_weight": "100g",
    }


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
            cols = {c.lower().strip(): c for c in df.columns}
            n_keys = ["product", "name", "item", "title"]
            p_keys = ["price", "cost", "rate", "mrp", "amount"]
            w_keys = ["weight", "qty", "pack", "size", "unit"]
            d_keys = ["desc", "detail", "about"]

            name_col = df.columns[0]
            price_col = None
            weight_col = None
            desc_col = None

            for c_low, orig in cols.items():
                if any(k in c_low for k in n_keys):
                    name_col = orig
                if any(k in c_low for k in p_keys) and not price_col:
                    price_col = orig
                if any(k in c_low for k in w_keys) and not weight_col:
                    weight_col = orig
                if any(k in c_low for k in d_keys) and not desc_col:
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

                catalog.append({
                    "id": f"PROD_{idx+1:02d}",
                    "name": p_name,
                    "weight": w_val,
                    "price": clean_p,
                    "badge": meta["badge"],
                    "tagline": meta["tagline"],
                    "description": s_desc,
                    "image": meta["image"],
                })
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
        out.append({
            "id": pid,
            "name": title,
            "weight": m["default_weight"],
            "price": m["default_price"],
            "badge": m["badge"],
            "tagline": m["tagline"],
            "description": m["description"],
            "image": m["image"],
        })
    return out


def send_whatsapp_text(recipient: str, text_body: str):
    try:
        api_url = st.secrets.get("WHATSAPP_API_URL", "")
        api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        api_url, api_token = "", ""

    if not api_url or not api_token:
        return True, "DEMO_MODE_ACTIVE"

    headers = {
