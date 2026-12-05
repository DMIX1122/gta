import streamlit as st
import pandas as pd
import easyocr
import numpy as np
from PIL import Image
import io
import re

from streamlit_paste_button import paste_image_button as pbutton

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("📸 Распознавание 24/7 через Ctrl+V")

# --- Данные (База предметов и магазинов) ---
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
    
    # Заранее заполняем 9-й магазин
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

# --- EasyOCR ---
@st.cache_resource
def load_ocr():
    return easyocr.Reader(['ru', 'en'], gpu=False)

def parse_image_with_easyocr(image):
    try:
        reader = load_ocr()
        img_array = np.array(image)
        results = reader.readtext(img_array, detail=1, paragraph=False)
        
        # Сортируем по вертикали, чтобы правильно сопоставить названия и цены
        results.sort(key=lambda x: (x[0][0][1], x[0][0][0]))
        
        parsed = {}
        current_name = None
        debug_texts = []

        for (bbox, text, prob) in results:
            text = text.strip()
            debug_texts.append(f"{text} (уверенность: {prob:.2f})")
            
            price_match = re.search(r'(\d[\d\s]*)\s*\$?', text)
            
            # Улучшенная проверка на цену (короткая строка с цифрами)
            is_price = False
            if price_match and len(text) < 10:
                if not re.search('[a-zA-Zа-яА-Я]{2,}', text):
                    is_price = True

            if is_price:
                price = int(price_match.group(1).replace(' ', ''))
                if current_name:
                    parsed[current_name] = price
                    current_name = None
            else:
                # Отсеиваем длинные описания и системный текст
                if len(text) < 25 and not any(ignore in text for ignore in ["Всё", "Продукты", "Электроника", "Инструменты", "Разное", "Поиск", "Выход", "ESC", "FPS", "RTT", "TX", "RX"]):
                    current_name = text.strip(' .,;:!?')
                
        return parsed, debug_texts
    except Exception as e:
        st.error(f"Ошибка EasyOCR: {e}")
        return {}, []

# --- Вкладки ---
tab_ai, tab_analysis = st.tabs(["📸 Вставка из буфера (Ctrl+V)", "📈 Анализ и Расчет"])

# ============================================================
# ВКЛАДКА 1: ВСТАВКА ИЗ БУФЕРА
# ============================================================
with tab_ai:
    st.header("Вставка скриншота из буфера обмена")
    st.write("1. Сделайте скриншот в игре (Print Screen).")
    st.write("2. Нажмите на кнопку ниже и нажмите **Ctrl+V** (или Cmd+V).")
    
    shop_select = st.selectbox("В какой магазин загружаем данные?", st.session_state['shops'])
    
    paste_result = pbutton("📋 Вставить скриншот из буфера")
    
    if paste_result.image_data is not None:
        image = paste_result.image_data
        st.success("✅ Изображение успешно вставлено!")
        st.image(image, caption="Вставленный скриншот", width=500)
        
        if st.button("🚀 Распознать и сохранить", type="primary"):
            with st.spinner("EasyOCR читает цены..."):
                parsed_data, debug_texts = parse_image_with_easyocr(image)
                
                # --- БЛОК ОТЛАДКИ ---
                with st.expander("🔍 Что увидела нейросеть (нажмите, чтобы раскрыть)"):
                    st.write("Если здесь есть названия предметов, но они не сохранились, значит текст не совпал с базой.")
                    st.text("\n".join(debug_texts))
                # --------------------
                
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
                    
                    if count > 0:
                        st.success(f"Успешно сохранено {count} предметов в {shop_select}!")
                        st.rerun()
                    else:
                        st.warning("Распознал текст, но не смог сопоставить его с названиями. Посмотрите блок отладки выше.")
                else:
                    st.warning("EasyOCR не нашел ни одной пары 'Название - Цена'. Попробуйте сделать скриншот крупнее.")

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ
# ============================================================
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
        st.warning("Пока нет данных для анализа.")
    else:
        result = result.sort_values("Прибыль за 1 шт", ascending=False)
        result = result[result["Прибыль за 1 шт"] > 0]
        st.subheader("🏆 Топ прибыльных позиций")
        st.dataframe(result.style.format(precision=1), use_container_width=True)

    st.divider()
    st.subheader("🛠 Ручная корректировка")
    st.write("Если ИИ ошибся или не нашел, поправьте данные в таблице ниже.")
    edited_df = st.data_editor(df, use_container_width=True, height=500, key="manual_editor")
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        st.rerun()
