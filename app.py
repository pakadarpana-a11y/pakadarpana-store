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

@st.cache_data(ttl=60)
def fetch_sheet_lookup():
    lookup = []
    try:
        df = pd.read_csv(GSHEET_CSV_URL).dropna(how="all")
        col_names = [str(c).strip() for c in df.columns if "unnamed" not in str(c).lower()]
        if col_names:
            all_rows = [col_names] + df.values.tolist()
        else:
            all_rows = df.values.tolist()
        for raw_row in all_rows:
            vals = [str(v).strip() for v in raw_row if pd.notna(v) and str(v).strip().lower() != "nan"]
            row_text = " ".join(vals).lower()
            nums = []
            weights = []
            for v in vals:
                v_clean = v.replace("₹", "").replace("Rs.", "").replace("Rs", "").replace(",", "").strip()
                if any(u in v_clean.lower() for u in ["gm", "gms", "kg", "ml", "50g", "100g", "200g", "250g", "500g"]):
                    weights.append(v_clean)
                else:
                    try:
                        n = float(v_clean)
                        if n > 0:
                            nums.append(n)
                    except Exception:
                        pass
            lookup.append(dict(text=row_text, nums=nums, weights=weights))
    except Exception:
        pass
    return lookup

def find_from_sheet(lookup, keywords, default_price, default_weight, force_weight=None):
    price = default_price
    weight = force_weight if force_weight else default_weight
    for item in lookup:
        if all(k in item["text"] for k in keywords):
            if item["nums"]:
                price = item["nums"][-1]
            if not force_weight and item["weights"]:
                weight = item["weights"][0]
            elif not force_weight and len(item["nums"]) >= 2:
                first_num = int(item["nums"][0])
                if first_num in [50, 100, 150, 200, 250, 500, 1000]:
                    weight = str(first_num) + "g"
            break
    return price, weight

def get_catalog():
    lookup = fetch_sheet_lookup()

    p_pure, w_pure = find_from_sheet(lookup, ["pure"], 280.0, "250g")
    if p_pure == 280.0:
        p_pure, w_pure = find_from_sheet(lookup, ["100"], 280.0, "250g")
    p_90, w_90 = find_from_sheet(lookup, ["90"], 250.0, w_pure)
    p_80, w_80 = find_from_sheet(lookup, ["80"], 220.0, w_pure)

    p_pep, w_pep = find_from_sheet(lookup, ["pepper"], 150.0, "100g")
    p_card, _ = find_from_sheet(lookup, ["cardamom"], 350.0, "100g", force_weight="100g")
    if p_card == 350.0:
        p_card, _ = find_from_sheet(lookup, ["cardamon"], 350.0, "100g", force_weight="100g")
    p_cin, _ = find_from_sheet(lookup, ["cinnamon"], 120.0, "100g", force_weight="100g")
    p_clv, _ = find_from_sheet(lookup, ["clove"], 130.0, "50g", force_weight="50g")

    blends = []
    blends.append(dict(id="COFFEE_PURE", label="Pure Coffee", price=p_pure, weight=w_pure))
    blends.append(dict(id="COFFEE_90_10", label="90% Coffee 10% Chicory", price=p_90, weight=w_90))
    blends.append(dict(id="COFFEE_80_20", label="80% Coffee 20% Chicory", price=p_80, weight=w_80))

    items = []
    c1 = dict(id="COFFEE", is_coffee=True, name="Estate Roasted Filter Coffee", blends=blends, badge="☕ Shade-Grown Estate Roast", tag="South Indian Artisanal Blend", desc="Slow-roasted in small batches from highland beans. Brews a thick velvety decoction with dark cocoa notes.", img=IMG_COFFEE)
    c2 = dict(id="PEPPER", is_coffee=False, name="Black Pepper", weight=w_pep, price=p_pep, badge="🔥 High-Piperine Estate Harvest", tag="Sun-Dried Estate Black Gold", desc="Vine-ripened and naturally sun-dried to lock in a bold woody aroma and sharp lingering heat.", img=IMG_PEPPER)
    c3 = dict(id="CARDAMOM", is_coffee=False, name="Cardamom", weight="100g", price=p_card, badge="🏆 8mm+ Bold Export Grade", tag="Hand-picked Western Ghats Green Pods", desc="Harvested at peak maturity from misty estates, our bold emerald-green cardamom pods burst with sweet floral essential oils.", img=IMG_CARDAMOM)
    c4 = dict(id="CINNAMON", is_coffee=False, name="Cinnamon", weight="100g", price=p_cin, badge="🌿 Pure Aromatic Bark", tag="Sweet, Warm & Fragrant Quills", desc="Delicately hand-rolled quills with a warm sweet-spicy fragrance and zero harsh bitterness.", img=IMG_CINNAMON)
    c5 = dict(id="CLOVE", is_coffee=False, name="Hand-Picked Whole Cloves", weight="50g", price=p_clv, badge="✨ Oil-Rich Whole Buds", tag="Hand-Sorted Whole Laung", desc="Plump reddish-brown whole clove buds brimming with natural eugenol oil and warming sweetness.", img=IMG_CLOVE)
    items.append(c1)
    items.append(c2)
    items.append(c3)
    items.append(c4)
    items.append(c5)
    return items

def build_sku_map(catalog):
    sku_map = dict()
    for p in catalog:
        if p["is_coffee"]:
            for b in p["blends"]:
                sku_map[b["id"]] = dict(id=b["id"], name=p["name"] + " (" + b["label"] + ")", weight=b["weight"], price=b["price"])
        else:
            sku_map[p["id"]] = dict(id=p["id"], name=p["name"], weight=p["weight"], price=p["price"])
    return sku_map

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
    owner_msg = "🚨 *NEW ORDER — #" + str(order_id) + "*\n\n👤 *Customer:*
