import streamlit as st
import pandas as pd
import requests
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

st.set_page_config(page_title="Pakadarpana", page_icon="🌿", layout="centered")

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
        all_rows = [col_names] + df.values.tolist() if col_names else df.values.tolist()
        for raw_row in all_rows:
            vals = [str(v).strip() for v in raw_row if pd.notna(v) and str(v).strip().lower() != "nan"]
            row_text = " ".join(vals).lower()
            nums = []
            weights = []
            for v in vals:
                vc = v.replace("₹", "").replace("Rs.", "").replace("Rs", "").replace(",", "").strip()
                u_list = ["gm", "gms", "kg", "ml", "50g", "100g", "200g", "250g", "500g"]
                if any(u in vc.lower() for u in u_list):
                    weights.append(vc)
                else:
                    try:
                        n = float(vc)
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
                fn = int(item["nums"][0])
                if fn in [50, 100, 150, 200, 250, 500, 1000]:
                    weight = str(fn) + "g"
            break
    return price, weight

def make_item(pid, is_cof, name, weight, price, badge, tag, desc, img, blends=None):
    d = dict()
    d["id"] = pid
    d["is_coffee"] = is_cof
    d["name"] = name
    d["weight"] = weight
    d["price"] = price
    d["badge"] = badge
    d["tag"] = tag
    d["desc"] = desc
    d["img"] = img
    d["blends"] = blends
    return d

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

    d_cof = "Slow-roasted in small batches from highland beans for a rich velvety decoction."
    d_pep = "Vine-ripened and sun-dried to lock in a bold woody aroma and sharp lingering heat."
    d_crd = "Harvested from misty estates, our bold green cardamom pods burst with floral oils."
    d_cin = "Delicately hand-rolled quills with a warm sweet-spicy fragrance and zero bitterness."
    d_clv = "Plump reddish-brown whole clove buds brimming with natural oil and warming sweetness."

    items = []
    c1 = make_item("COFFEE", True, "Estate Roasted Filter Coffee", w_pure, p_pure, "☕ Shade-Grown Estate Roast", "South Indian Artisanal Blend", d_cof, IMG_COFFEE, blends)
    c2 = make_item("PEPPER", False, "Black Pepper", w_pep, p_pep, "🔥 High-Piperine Harvest", "Sun-Dried Estate Black Gold", d_pep, IMG_PEPPER)
    c3 = make_item("CARDAMOM", False, "Cardamom", "100g", p_card, "🏆 8mm+ Bold Export Grade", "Western Ghats Green Pods", d_crd, IMG_CARDAMOM)
    c4 = make_item("CINNAMON", False, "Cinnamon", "100g", p_cin, "🌿 Pure Aromatic Bark", "Sweet & Fragrant Quills", d_cin, IMG_CINNAMON)
    c5 = make_item("CLOVE", False, "Hand-Picked Whole Cloves", "50g", p_clv, "✨ Oil-Rich Whole Buds", "Hand-Sort
