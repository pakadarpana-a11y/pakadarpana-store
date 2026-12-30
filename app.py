import streamlit as st
import pandas as pd
import requests
import random
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

st.set_page_config(page_title="Pakadarpana", page_icon="🌿", layout="centered")

GSHEET_ID = "1qs0itoGSfRCm1BfOZPk04LJTG35vJeuTuhaoYUY2w9o"
BASE_URL = "https://docs.google.com/spreadsheets/d/"
GSHEET_CSV_URL = BASE_URL + GSHEET_ID + "/export?format=csv"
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
        cols = [str(c).strip() for c in df.columns if "unnamed" not in str(c).lower()]
        rows = [cols] + df.values.tolist() if cols else df.values.tolist()
        u_list = ["gm", "gms", "kg", "ml", "50g", "100g", "200g", "250g", "500g"]
        for raw_row in rows:
            vals = [str(v).strip() for v in raw_row if pd.notna(v)]
            vals = [v for v in vals if v.lower() != "nan"]
            row_text = " ".join(vals).lower()
            nums = []
            weights = []
            for v in vals:
                vc = v.replace("₹", "").replace("Rs.", "").replace("Rs", "")
                vc = vc.replace(",", "").strip()
                if any(u in vc.lower() for u in u_list):
                    weights.append(vc)
                else:
                    try:
                        n = float(vc)
                        if n > 0:
                            nums.append(n)
                    except Exception:
                        pass
            rec = dict()
            rec["text"] = row_text
            rec["nums"] = nums
            rec["weights"] = weights
            lookup.append(rec)
    except Exception:
        pass
    return lookup

def find_from_sheet(lookup, kw, def_p, def_w, force_w=None):
    price = def_p
    weight = force_w if force_w else def_w
    valid_w = [50, 100, 150, 200, 250, 500, 1000]
    for item in lookup:
        if kw in item["text"]:
            if item["nums"]:
                price = item["nums"][-1]
            if not force_w and item["weights"]:
                weight = item["weights"][0]
            elif not force_w and len(item["nums"]) >= 2:
                fn = int(item["nums"][0])
                if fn in valid_w:
                    weight = str(fn) + "g"
            break
    return price, weight

def make_blend(bid, label, price, weight):
    b = dict()
    b["id"] = bid
    b["label"] = label
    b["price"] = price
    b["weight"] = weight
    return b

def get_catalog():
    lk = fetch_sheet_lookup()
    p_pure, w_pure = find_from_sheet(lk, "pure", 280.0, "250g")
    if p_pure == 280.0:
        p_pure, w_pure = find_from_sheet(lk, "100", 280.0, "250g")
    p_90, w_90 = find_from_sheet(lk, "90", 250.0, w_pure)
    p_80, w_80 = find_from_sheet(lk, "80", 220.0, w_pure)

    p_pep, w_pep = find_from_sheet(lk, "pepper", 150.0, "100g")
    p_card, _ = find_from_sheet(lk, "cardamom", 350.0, "100g", "100g")
    if p_card == 350.0:
        p_card, _ = find_from_sheet(lk, "cardamon", 350.0, "100g", "100g")
    p_cin, _ = find_from_sheet(lk, "cinnamon", 120.0, "100g", "100g")
    p_clv, _ = find_from_sheet(lk, "clove", 130.0, "50g", "50g")

    blends = []
    blends.append(make_blend("COFFEE_PURE", "Pure Coffee", p_pure, w_pure))
    blends.append(make_blend("COFFEE_90_10", "90% Coffee 10% Chicory", p_90, w_90))
    blends.append(make_blend("COFFEE_80_20", "80% Coffee 20% Chicory", p_80, w_80))

    items = []

    c1 = dict()
    c1["id"] = "COFFEE"
    c1["is_coffee"] = True
    c1["name"] = "Estate Roasted Filter Coffee"
    c1["weight"] = w_pure
    c1["price"] = p_pure
    c1["badge"] = "☕ Shade-Grown Estate Roast"
    c1["tag"] = "South Indian Artisanal Blend"
    c1["desc"] = "Slow-roasted in small batches from highland beans for a rich decoction."
    c1["img"] = IMG_COFFEE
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
    c2["desc"] = "Vine-ripened and sun-dried to lock in a bold aroma and sharp heat."
    c2["img"] = IMG_PEPPER
    items.append(c2)

    c3 = dict()
    c3["id"] = "CARDAMOM"
    c3["is_coffee"] = False
    c3["name"] = "Cardamom"
    c3["weight"] = "100g"
    c3["price"] = p_card
    c3["badge"] = "🏆 8mm+ Bold Export Grade"
    c3["tag"] = "Western Ghats Green Pods"
    c3["desc"] = "Harvested from misty estates, bold green pods bursting with sweet oils."
    c3["img"] = IMG_CARDAMOM
    items.append(c3)

    c4 = dict()
    c4["id"] = "CINNAMON"
    c4["is_coffee"] = False
    c4["name"] = "Cinnamon"
    c4["weight"] = "100g"
    c4["price"] = p_cin
    c4["badge"] = "🌿 Pure Aromatic Bark"
    c4["tag"] = "Sweet & Fragrant Quills"
    c4["desc"] = "Delicately hand-rolled quills with a warm sweet-spicy fragrance."
    c4["img"] = IMG_CINNAMON
    items.append(c4)

    c5 = dict()
    c5["id"] = "CLOVE"
    c5["is_coffee"] = False
    c5["name"] = "Hand-Picked Whole Cloves"
    c5["weight"] = "50g"
    c5["price"] = p_clv
    c5["badge"] = "✨ Oil-Rich Whole Buds"
    c5["tag"] = "Hand-Sorted Whole Laung"
    c5["desc"] = "Plump reddish-brown whole clove buds brimming with natural oil."
    c5["img"] = IMG_CLOVE
    items.append(c5)

    return items

def build_sku_map(catalog):
    sku_map = dict()
    for p in catalog:
        if p["is_coffee"]:
            for b in p["blends"]:
                s = dict()
                s["id"] = b["id"]
                s["name"] = p["name"] + " (" + b["label"] + ")"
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
        api_url = st.secrets.get("WHATSAPP_API_URL", "")
        api_token = st.secrets.get("WHATSAPP_API_TOKEN", "")
    except Exception:
        api_url = ""
        api_token = ""
    if not api_url or not api_token:
        return True, "DEMO_MODE_ACTIVE"
    req_headers = dict()
    req_headers["Authorization"] = "Bearer " + 
