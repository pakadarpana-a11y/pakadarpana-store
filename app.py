import streamlit as st
import requests
import random
import json
from urllib.parse import quote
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

def save_order_to_gsheet(orec):
    try:
        w_url = st.secrets.get("GSHEET_WEBHOOK_URL", "")
    except Exception:
        w_url = ""
    if not w_url:
        return False
    pld = dict()
    pld["order_id"] = orec["order_id"]
    pld["date"] = orec["date"]
    pld["phone"] = orec["phone"]
    pld["customer_name"] = orec.get("customer_name", "")
    pld["address"] = orec.get("address", "")
    pld["pin_code"] = orec.get("pin_code", "")
    pld["
