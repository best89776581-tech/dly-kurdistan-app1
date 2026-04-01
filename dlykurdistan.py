import streamlit as st
import pandas as pd
import os
from datetime import datetime

# 1. ڕێکخستنی لاپەڕە
st.set_page_config(page_title="DLY KURDISTAN", layout="wide", initial_sidebar_state="collapsed")

# 2. دروستکردنی فۆڵدەر و فایلەکان
if not os.path.exists("saved_images"): os.makedirs("saved_images")
DATA_FILE = "products.csv"
CAT_FILE = "categories.txt"

if not os.path.exists(CAT_FILE):
    with open(CAT_FILE, "w", encoding="utf-8") as f:
        f.write("خواردن\nباخەوات\nشوشەوات")

if not os.path.exists(DATA_FILE):
    pd.DataFrame(columns=["id", "name", "price", "category", "img_path"]).to_csv(DATA_FILE, index=False)

def load_data():
    try: return pd.read_csv(DATA_FILE)
    except: return pd.DataFrame(columns=["id", "name", "price", "category", "img_path"])

def load_cats():
    if os.path.exists(CAT_FILE):
        with open(CAT_FILE, "r", encoding="utf-8") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    return ["خواردن", "باخەوات", "شوشەوات"]

# 3. ستایلی کارتەکان
st.markdown("""
    <style>
    [data-testid="stSidebar"], hr { display: none !important; }
    .main { direction: rtl; text-align: right; }
    .product-card {
        background-color: white; border-radius: 12px; border: 1px solid #eee;
        margin-bottom: 15px; text-align: center; box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        padding: 10px;
    }
    .price-tag { color: #2ecc71; font-weight: bold; font-size: 1.1rem; }
    .item-name { color: #333; font-size: 1rem; font-weight: bold; padding: 5px; }
    </style>
    """, unsafe_allow_html=True)

# 4. لۆگۆ و ناونیشان
if os.path.exists("image.png"):
    col1, col2, col3 = st.columns([1,1,1])
    with col2: st.image("image.png", width=120)
st.markdown("<h2 style='text-align: center;'>مارکێتی دڵی کوردستان</h2>", unsafe_allow_html=True)

# 5. گەڕان
search_query = st.text_input("", placeholder="🔍 ناوی کاڵا بنووسە بۆ گەڕان...")

# 6. پیشاندانی کاڵاکان
df = load_data()
all_categories = load_cats()

if search_query:
    results = df[df['name'].str.contains(search_query, na=False, case=False)]
    if not results.empty:
        cols = st.columns(2)
        for i, (idx, row) in enumerate(results.iterrows()):
            with cols[i % 2]:
                st.markdown('<div class="product-card">', unsafe_allow_html=True)
                if os.path.exists(str(row['img_path'])): st.image(row['img_path'], use_container_width=True)
                st.markdown(f'<div class="item-name">{row["name"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="price-tag">{row["price"]} د.ك</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
else:
    tabs = st.tabs(all_categories)
    for tab, sec in zip(tabs, all_categories):
        with tab:
            items = df[df["category"] == sec]
            if items.empty: st.info(f"هیچ کاڵایەک لە بەشی {sec} نییە")
            else:
                cols = st.columns(2)
                for i, (idx, row) in enumerate(items.iterrows()):
                    with cols[i % 2]:
                        st.markdown('<div class="product-card">', unsafe_allow_html=True)
                        if os.path.exists(str(row['img_path'])): st.image(row['img_path'], use_container_width=True)
                        st.markdown(f'<div class="item-name">{row["name"]}</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="price-tag">{row["price"]} د.ك</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

# 7. بەڕێوەبردن بە پاسۆرد
st.write("---")
with st.expander("⚙️ ڕێکخستنی مارکێت)"):
    pass_input = st.text_input("پاسۆرد", type="password")
    if pass_input == "09876543211":
        t1, t2 = st.tabs(["➕ زیادکردن", "🗑️ سڕینەوە"])
        with t1:
            new_c = st.text_input("ناوی بەشی نوێ")
            if st.button("زیادکردنی بەش"):
                if new_c:
                    with open(CAT_FILE, "a", encoding="utf-8") as f: f.write(f"\n{new_c}")
                    st.rerun()
            st.divider()
            with st.form("add_form", clear_on_submit=True):
                n = st.text_input("ناوی کاڵا")
                p = st.text_input("نرخ")
                c = st.selectbox("بەش", load_cats())
                m = st.file_uploader("وێنە", type=['jpg', 'png', 'jpeg'])
                if st.form_submit_button("بڵاوکردنەوە"):
                    if n and p and m:
                        img_p = f"saved_images/{datetime.now().strftime('%H%M%S')}.jpg"
                        with open(img_p, "wb") as f: f.write(m.getbuffer())
                        new_row = pd.DataFrame([[datetime.now().strftime('%Y%m%d%H%M%S'), n, p, c, img_p]], columns=df.columns)
                        pd.concat([load_data(), new_row]).to_csv(DATA_FILE, index=False)
                        st.rerun()
        with t2:
            if not df.empty:
                target = st.selectbox("هەڵبژاردن بۆ سڕینەوە", df['name'].tolist())
                if st.button("بیسڕەوە"):
                    df[df['name'] != target].to_csv(DATA_FILE, index=False)
                    st.rerun()