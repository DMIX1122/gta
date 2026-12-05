import streamlit as st
import pandas as pd
import easyocr
import numpy as np
from PIL import Image
import io
import re

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("📸 Локальное распознавание 24/7 (EasyOCR)")

# --- Данные (оставляем как было) ---
if 'items' not in st.session_state:
    st.session_state['items'] = [
        "Набор отверток", "Скотч", "Рация", "Веревка", "Пачка сигарет", "Дверной замок", 
        "Пачка сигар Estancia", "Бонг", "Зажигалка", "Стакан Кофе", "Бумбокс", "Аптечка", 
        "Пиво Ribwasser", "Гамбургер", "Гитара", "Молоко", "Лейка", "Банка eCola", 
        "Шоколад Meteorite", "Шоколад EgoChaser", "Кабельная стяжка", "SIM-карта", 
        "Бинт медицинский", "Нож", "Пустой мешок", "Игральные кости", "Лотерейный билет", 
        "Заготовка под ключ", "Вейп", "Кальян", "Роза", "Мишка", "Парашют", "Гриль", 
        "Семена картофеля", "Семена капусты", "Семена тыквы", "Семена кукурузы", 
        "Семена пшеницы", "Семена банана", "Кошелек", "Dragy", "Огурец", "Баклажан", 
        "Свекла", "Перец", "Бутылка воды", "Лук", "Морковь", "Яблоко", "Яйцо", "Сыр", 
        "Сливочное масло", "Помидор", "Рис", "Пшено", "Лапша", "Мед", "Баллончик с краской", 
        "Чипсы", "Корн-дог", "Лимонад"
    ]

if 'shops' not in st.session_state:
    st.session_state['shops'] = [f"24/7 №{i}" for i in range(1, 23)]

if 'df' not in st.session_state:
    cols = st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]
    st.session_state['df'] = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
    st.session_state['df']['Кол-во_в_наборе'] = 1.0

    # Данные 9-го магазина
    data_9 = {
        "Набор отверток": 450, "Скотч": 230, "Рация": 3110, "Веревка": 250, "Пачка сигарет": 115, 
        "Дверной замок": 3803, "Пачка сигар Estancia": 425, "Бонг": 2000, "Зажигалка": 250, 
        "Стакан Кофе": 300, "Бумбокс": 200, "Аптечка": 801, "Пиво Ribwasser": 250, "Гамбургер": 980, 
        "Гитара": 1603, "Молоко": 350, "Лейка": 1651, "Банка eCola": 960, "Шоколад Meteorite": 540, 
        "Шоколад EgoChaser": 480, "Кабельная стяжка": 400, "SIM-карта": 2000, "Бинт медицинский": 900, 
        "Нож": 650, "Пустой мешок": 320, "Игральные кости": 1400, "Лотерейный билет": 10000, 
        "Заготовка под ключ": 2000, "Вейп": 1326, "Кальян": 2593, "Роза": 2000, "Мишка": 2000, 
        "Парашют": 4500, "Гриль": 4000, "Семена картофеля": 250, "Семена капусты": 220, 
        "Семена тыквы": 360, "Семена кукурузы": 350, "Семена пшеницы": 200, "Семена банана": 650, 
        "Кошелек": 6275, "Dragy": 5238, "Огурец": 975, "Баклажан": 1005, "Свекла": 1003, 
        "Перец": 974, "Бутылка воды": 904, "Лук": 958, "Морковь": 1007, "Яблоко": 1004, 
        "Яйцо": 1109, "Сыр": 1194, "Сливочное масло": 1181, "Помидор": 976, "Рис": 1126, 
        "Пшено": 993, "Лапша": 1112, "Мед": 1378, "Баллончик с краской": 6002, "Чипсы": 800, 
        "Корн-дог": 850, "Лимонад": 900
    }
    for item, price in data_9.items():
        if item in st.session_state['df'].index:
            st.session_state['df'].loc[item, "24/7 №9"] = float(price)

    st.session_state['df'].loc["Пачка сигарет", "Кол-во_в_наборе"] = 12
    st.session_state['df'].loc["Пачка сигар Estancia", "Кол-во_в_наборе"] = 6

# --- Инициализация EasyOCR (кешируем, чтобы не грузить модель каждый раз) ---
@st.cache_resource
def load_ocr():
    # Загружаем русский и английский языки
    return easyocr.Reader(['ru', 'en'], gpu=False)

# --- Функция распознавания через EasyOCR ---
def parse_image_with_easyocr(image):
    try:
        reader = load_ocr()
        # Конвертируем PIL Image в numpy array (EasyOCR так работает)
        img_array = np.array(image)
        
        # Распознаем
        results = reader.readtext(img_array, detail=0, paragraph=False)
        
        # Результат — список строк. Нужно склеить и распарсить.
        # Обычно строки идут парами: "Название", "Цена" (или "Цена $")
        # Но EasyOCR может выдавать их вразнобой. Попробуем собрать пары.
        
        parsed = {}
        current_name = None
        
        for text in results:
            text = text.strip()
            # Проверяем, является ли текст ценой (только цифры, возможно с $)
            price_match = re.search(r'(\d[\d\s]*)\s*\$?', text)
            if price_match and len(text) < 15:  # Похоже на цену
                price = int(price_match.group(1).replace(' ', ''))
                if current_name:
                    parsed[current_name] = price
                    current_name = None
            else:
                # Это, вероятно, название предмета
                current_name = text
        
        return parsed
    except Exception as e:
        st.error(f"Ошибка EasyOCR: {e}")
        return {}

# --- Вкладки ---
tab_ai, tab_analysis = st.tabs(["📸 Загрузка скриншотов (EasyOCR)", "📈 Анализ и Расчет"])

with tab_ai:
    st.header("Распознавание магазина по скриншоту (локально)")
    st.write("Загрузите скриншот, выберите магазин, и EasyOCR попытается распознать цены.")
    
    shop_select = st.selectbox("В какой магазин загружаем?", st.session_state['shops'])
    uploaded_file = st.file_uploader("Загрузите скриншот магазина (png, jpg)", type=["png", "jpg", "jpeg"])
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Загруженный скриншот", width=400)
        
        if st.button("🚀 Распознать и сохранить", type="primary"):
            with st.spinner("EasyOCR читает цены (может занять 10-20 секунд)..."):
                parsed_data = parse_image_with_easyocr(image)
                
                if parsed_data:
                    count = 0
                    for item_name, price in parsed_data.items():
                        matched_item = None
                        for our_item in st.session_state['items']:
                            if our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower():
                                matched_item = our_item
                                break
                        
                        if matched_item:
                            st.session_state['df'].loc[matched_item, shop_select] = float(price)
                            count += 1
                    
                    st.success(f"Распознано {count} предметов в {shop_select}!")
                else:
                    st.warning("Не удалось распознать. Попробуйте другой скриншот.")
    
    st.info("💡 EasyOCR может ошибаться в названиях. Всегда проверяйте результат в таблице ниже.")

# --- Блок анализа (без изменений) ---
with tab_analysis:
    st.header("📈 Анализ выгоды")
    df = st.session_state['df']
    shops_cols = st.session_state['shops']
    shops_df = df[shops_cols].replace(0, pd.NA)
    qty = df["Кол-во_в_наборе"].replace(0, 1)
    price_per_unit = shops_df.div(qty, axis=0)
    
    min_prices = price_per_unit.min(axis=1)
    best_shop_idx = price_per_unit.idxmin(axis=1)
    
    result = pd.DataFrame(index=df.index)
    result["Где купить"] = best_shop_idx
    result["Цена за 1 шт (Закупка)"] = min_prices
    result["Цена за 1 шт (Маркет)"] = df["Маркет"]
    result["Прибыль за 1 шт"] = result["Цена за 1 шт (Маркет)"] - result["Цена за 1 шт (Закупка)"]
    result = result.dropna()
    
    if result.empty:
        st.warning("Пока нет данных.")
    else:
        result = result.sort_values("Прибыль за 1 шт", ascending=False)
        result = result[result["Прибыль за 1 шт"] > 0]
        st.subheader("🏆 Топ прибыльных позиций")
        st.dataframe(result.style.format(precision=1), use_container_width=True)

    st.divider()
    st.subheader("🛠 Ручная корректировка")
    # (Здесь можно оставить старый код data_editor для ручной правки)
    edited_df = st.data_editor(df, use_container_width=True, height=400, key="manual_editor")
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        st.rerun()
