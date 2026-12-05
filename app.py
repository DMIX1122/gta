import streamlit as st
import pandas as pd
import re
import os

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("📸 Ввод данных 24/7 и Анализ")

DATA_FILE = "data.csv"

# --- Инициализация данных ---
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

# Загрузка из файла, если он есть
if 'df' not in st.session_state:
    if os.path.exists(DATA_FILE):
        st.session_state['df'] = pd.read_csv(DATA_FILE, index_col=0)
        # Восстанавливаем колонки, если файл был старым
        for col in st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]:
            if col not in st.session_state['df'].columns:
                st.session_state['df'][col] = 1.0 if col == "Кол-во_в_наборе" else 0.0
    else:
        # Создаем новую таблицу
        cols = st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]
        st.session_state['df'] = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
        st.session_state['df']['Кол-во_в_наборе'] = 1.0
        
        # Заливаем данные 9-ки (для теста)
        data_9 = {
            "Набор отверток": 450, "Скотч": 230, "Рация": 3110, "Веревка": 250, "Пачка сигарет": 115, 
            "Дверной замок": 3803, "Пачка сигар Estancia": 425, "Бонг": 2000
        }
        for item, price in data_9.items():
            if item in st.session_state['df'].index:
                st.session_state['df'].loc[item, "24/7 №9"] = float(price)
        
        st.session_state['df'].to_csv(DATA_FILE)

# Функция для сохранения
def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# --- Вкладки ---
tab_shop, tab_market, tab_analysis = st.tabs([
    "🏪 Ввод цен магазинов", 
    "🛒 Ввод цен Маркета",
    "📈 Анализ и Расчет"
])

# ============================================================
# ВКЛАДКА 1: ВВОД МАГАЗИНОВ
# ============================================================
with tab_shop:
    st.header("Ввод цен магазинов 24/7")
    
    shop_select = st.selectbox("Выберите магазин для загрузки:", st.session_state['shops'], key="text_shop")
    
    text_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 450\nСкотч, 230\nРация, 3110",
        key="shop_text"
    )
    
    if st.button("🚀 Загрузить данные в магазин", type="primary"):
        if text_data:
            count = 0
            lines = text_data.strip().split('\n')
            
            for line in lines:
                if ',' in line:
                    parts = line.rsplit(',', 1)
                    if len(parts) == 2:
                        item_name = str(parts[0]).strip()
                        price_str = str(parts[1]).strip().replace('$', '').replace(' ', '')
                        
                        try:
                            price = float(price_str)
                            matched_item = None
                            for our_item in st.session_state['items']:
                                if isinstance(our_item, str) and isinstance(item_name, str):
                                    if our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower():
                                        matched_item = our_item
                                        break
                            
                            if matched_item:
                                st.session_state['df'].loc[matched_item, shop_select] = price
                                count += 1
                        except ValueError:
                            continue
            
            if count > 0:
                save_data() # Сохраняем в файл
                st.success(f"Успешно загружено {count} предметов в {shop_select}!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки.")

# ============================================================
# ВКЛАДКА 2: ВВОД МАРКЕТА
# ============================================================
with tab_market:
    st.header("Ввод цен на Маркетплейсе")
    
    market_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 600\nСкотч, 400\nРация, 5000",
        key="market_text"
    )
    
    if st.button("🚀 Загрузить данные в Маркет", type="primary"):
        if market_data:
            count = 0
            lines = market_data.strip().split('\n')
            
            for line in lines:
                if ',' in line:
                    parts = line.rsplit(',', 1)
                    if len(parts) == 2:
                        item_name = str(parts[0]).strip()
                        price_str = str(parts[1]).strip().replace('$', '').replace(' ', '')
                        
                        try:
                            price = float(price_str)
                            matched_item = None
                            for our_item in st.session_state['items']:
                                if isinstance(our_item, str) and isinstance(item_name, str):
                                    if our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower():
                                        matched_item = our_item
                                        break
                            
                            if matched_item:
                                st.session_state['df'].loc[matched_item, "Маркет"] = price
                                count += 1
                        except ValueError:
                            continue
            
            if count > 0:
                save_data() # Сохраняем в файл
                st.success(f"Успешно загружено {count} предметов в Маркет!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки.")

# ============================================================
# ВКЛАДКА 3: АНАЛИЗ
# ============================================================
with tab_analysis:
    st.header("📈 Анализ выгоды")
    df = st.session_state['df']
    shops_cols = st.session_state['shops']
    
    shops_df = df[shops_cols].replace(0, pd.NA)
    qty = df["Кол-во_в_наборе"].replace(0, 1)
    price_per_unit = shops_df.div(qty, axis=0)
    
    min_prices = price_per_unit.min(axis=1)
    valid_rows = price_per_unit.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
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
    st.subheader("🛠 Ручная корректировка (все данные)")
    edited_df = st.data_editor(df, use_container_width=True, height=500, key="manual_editor")
    
    # Если пользователь что-то изменил вручную, сохраняем
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        save_data() # Сохраняем в файл
        st.rerun()
