import streamlit as st
import pandas as pd
import re

# ... (все ваши импорты и база данных items/shops/df остаются без изменений) ...

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("📸 Ввод данных 24/7")

# --- Данные ---
if 'items' not in st.session_state:
    st.session_state['items'] = [...] # (Ваш список предметов)
if 'shops' not in st.session_state:
    st.session_state['shops'] = [f"24/7 №{i}" for i in range(1, 23)]
if 'df' not in st.session_state:
    # (Ваша инициализация df с данными 9-ки)
    pass

# --- Вкладки ---
tab_text, tab_ai, tab_analysis = st.tabs([
    "⌨️ Быстрый ввод (Текст)",
    "📸 Вставка из буфера (Ctrl+V)", 
    "📈 Анализ и Расчет"
])

# ============================================================
# ВКЛАДКА 1: БЫСТРЫЙ ТЕКСТОВЫЙ ВВОД (ТО, ЧТО Я БУДУ ПРИСЫЛАТЬ)
# ============================================================
with tab_text:
    st.header("Массовый ввод из текста")
    st.write("Вставьте сюда данные, которые я пришлю в ответ на ваш скриншот.")
    
    shop_select = st.selectbox("Выберите магазин для загрузки:", st.session_state['shops'], key="text_shop")
    
    text_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 450\nСкотч, 230\nРация, 3110"
    )
    
    if st.button("🚀 Загрузить данные в базу", type="primary"):
        if text_data:
            count = 0
            lines = text_data.strip().split('\n')
            for line in lines:
                if ',' in line:
                    parts = line.rsplit(',', 1)
                    item_name = parts[0].strip()
                    price_str = parts[1].strip().replace('$', '').replace(' ', '')
                    
                    try:
                        price = float(price_str)
                        # Ищем совпадение в базе (нечеткий поиск)
                        matched_item = None
                        for our_item in st.session_state['items']:
                            if our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower():
                                matched_item = our_item
                                break
                        
                        if matched_item:
                            st.session_state['df'].loc[matched_item, shop_select] = price
                            count += 1
                    except ValueError:
                        continue
            
            if count > 0:
                st.success(f"Успешно загружено {count} предметов в {shop_select}!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки. Проверьте формат.")
        else:
            st.warning("Поле пустое.")

# ... (Вкладки 2 и 3 с ИИ и Анализом остаются как были) ...
