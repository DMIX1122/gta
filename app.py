import streamlit as st
import pandas as pd
import re
import os

st.set_page_config(page_title="GTA 5 RP: Фарм с учетом спроса", layout="wide")
st.title("📦 Анализ выгоды с учетом спроса и веса")

DATA_FILE = "data.csv"

# --- Настройки багажника и рынка ---
st.sidebar.header("⚙️ Настройки")
trunk_capacity = st.sidebar.number_input("Вместимость багажника (кг)", min_value=1.0, value=50.0, step=1.0)
st.sidebar.info("Стандартный багажник в GTA 5 RP.")

# --- НОВАЯ НАСТРОЙКА ---
market_share = st.sidebar.slider(
    "Ваша доля рынка (%)", 
    min_value=1, max_value=100, value=20, step=1,
    help="Какой процент от общего спроса вы сможете забрать? Например, если общий спрос 100 бинтов, а вы ставите 20%, значит вы сможете продать 20 бинтов."
)

# --- Инициализация базовых списков (без изменений) ---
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
    st.session_state['shops'] = [f"24/7 №{i}" for i in range(1, 23)] + ["Заправка LTD", "Амунка"]

# Функция загрузки/создания DataFrame
def load_data():
    expected_columns = ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]
    
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE, index_col=0)
            if "Вес 1 шт" not in df.columns: df["Вес 1 шт"] = 1.0
            if "Спрос в день" not in df.columns: df["Спрос в день"] = 1.0
        except Exception:
            df = pd.DataFrame(0.0, index=st.session_state['items'], columns=expected_columns)
    else:
        df = pd.DataFrame(0.0, index=st.session_state['items'], columns=expected_columns)
        
        weights = {
            "Набор отверток": 0.06, "Скотч": 0.1, "Рация": 0.3, "Веревка": 0.35, 
            "Пачка сигарет": 0.02, "Дверной замок": 0.7, "Пачка сигар Estancia": 0.025, 
            "Бонг": 0.7, "Зажигалка": 0.012, "Стакан Кофе": 0.6, "Бумбокс": 5.3, 
            "Аптечка": 0.2, "Пиво Ribwasser": 0.5, "Гамбургер": 0.1, "Гитара": 5.0, 
            "Молоко": 0.5, "Лейка": 0.5, "Банка eCola": 0.33, "Шоколад Meteorite": 0.05, 
            "Шоколад EgoChaser": 0.05, "Кабельная стяжка": 0.001, "SIM-карта": 0.18, 
            "Бинт медицинский": 0.02, "Нож": 0.18, "Пустой мешок": 0.08, "Игральные кости": 0.01, 
            "Лотерейный билет": 0.005, "Заготовка под ключ": 0.3, "Вейп": 0.04, "Кальян": 3.4, 
            "Роза": 0.07, "Мишка": 0.25, "Парашют": 4.0, "Гриль": 4.5, "Семена картофеля": 0.02, 
            "Семена капусты": 0.02, "Семена тыквы": 0.02, "Семена кукурузы": 0.02, 
            "Семена пшеницы": 0.02, "Семена банана": 0.02, "Кошелек": 0.3, "Dragy": 0.38, 
            "Огурец": 0.15, "Баклажан": 0.3, "Свекла": 0.25, "Перец": 0.12, "Бутылка воды": 0.5, 
            "Лук": 0.1, "Морковь": 0.12, "Яблоко": 0.15, "Яйцо": 0.06, "Сыр": 0.2, 
            "Сливочное масло": 0.18, "Помидор": 0.15, "Рис": 0.4, "Пшено": 0.4, "Лапша": 0.1, 
            "Мед": 0.4, "Баллончик с краской": 0.38, "Чипсы": 0.1, "Корн-дог": 0.35, "Лимонад": 0.33
        }
        for item, weight in weights.items():
            if item in df.index: df.loc[item, "Вес 1 шт"] = weight

        base_demand = {
            "Бинт медицинский": 100, "Пиво Ribwasser": 50, "Кабельная стяжка": 10, 
            "Гитара": 2, "Кошелек": 1, "Парашют": 1, "Набор отверток": 5
        }
        for item, demand in base_demand.items():
            if item in df.index: df.loc[item, "Спрос в день"] = demand
                
    for col in expected_columns:
        if col not in df.columns:
            if col == "Вес 1 шт": df[col] = 1.0
            elif col == "Спрос в день": df[col] = 1.0
            else: df[col] = 0.0
                
    return df[expected_columns]

if 'df' not in st.session_state:
    st.session_state['df'] = load_data()

def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# --- Вкладки ---
tab_shop, tab_market, tab_analysis = st.tabs([
    "🏪 Ввод цен магазинов", 
    "🛒 Ввод цен Маркета",
    "📈 Анализ и Расчет"
])

# (Вкладки 1 и 2 остаются без изменений)
with tab_shop:
    st.header("Ввод цен магазинов")
    shop_select = st.selectbox("Выберите магазин для загрузки:", st.session_state['shops'], key="text_shop")
    text_data = st.text_area("Вставьте сюда текст в формате 'Название, Цена'", height=300, key="shop_text")
    if st.button("🚀 Загрузить данные в магазин", type="primary"):
        if text_data:
            count = 0
            for line in text_data.strip().split('\n'):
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
                        except ValueError: continue
            if count > 0:
                save_data()
                st.success(f"Успешно загружено {count} предметов в {shop_select}!")
                st.rerun()

with tab_market:
    st.header("Ввод цен на Маркетплейсе")
    market_data = st.text_area("Вставьте сюда текст в формате 'Название, Цена'", height=300, key="market_text")
    if st.button("🚀 Загрузить данные в Маркет", type="primary"):
        if market_data:
            count = 0
            for line in market_data.strip().split('\n'):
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
                        except ValueError: continue
            if count > 0:
                save_data()
                st.success(f"Успешно загружено {count} предметов в Маркет!")
                st.rerun()

# ============================================================
# ВКЛАДКА 3: АНАЛИЗ (ИЗМЕНЕН)
# ============================================================
with tab_analysis:
    st.header(f"📈 Анализ выгоды (Багажник: {trunk_capacity} кг, Ваша доля: {market_share}%)")
    
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    
    shops_df = df[shops_cols].replace(0, pd.NA)
    min_prices = shops_df.min(axis=1)
    valid_rows = shops_df.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
    result = pd.DataFrame(index=df.index)
    result["Вес 1 шт"] = df["Вес 1 шт"]
    result["Общий спрос в день"] = df["Спрос в день"]
    result["Где купить"] = best_shop_idx
    result["Цена закупки"] = min_prices
    result["Цена продажи (Маркет)"] = df["Маркет"]
    result["Прибыль с 1 шт"] = result["Цена продажи (Маркет)"] - result["Цена закупки"]
    
    # Сколько влезает в багажник
    result["Влезет в багажник (шт)"] = (trunk_capacity / result["Вес 1 шт"]).apply(lambda x: int(x) if pd.notnull(x) and x != float('inf') else 0)
    
    # НОВЫЙ РАСЧЕТ: сколько вы лично сможете продать с учетом доли рынка
    result["Ваш объем продаж (шт)"] = (result["Общий спрос в день"] * (market_share / 100)).apply(lambda x: int(x) if pd.notnull(x) else 0)
    
    # Реальный объем продаж: минимум из того, что влезает в багажник, и того, что вы можете продать по вашей доле
    result["Реально продать в день"] = result[["Влезет в багажник (шт)", "Ваш объем продаж (шт)"]].min(axis=1)
    
    # Прибыль за день
    result["Прибыль в день"] = result["Прибыль с 1 шт"] * result["Реально продать в день"]
    
    result = result.dropna(subset=["Цена закупки", "Цена продажи (Маркет)"])
    
    if result.empty:
        st.warning("Пока нет данных для анализа. Введите цены в магазины и на маркет.")
    else:
        result = result.sort_values("Прибыль в день", ascending=False)
        result = result[result["Прибыль в день"] > 0]
        
        st.subheader("🏆 Самые выгодные позиции (с учетом вашей доли рынка)")
        
        # Выбираем колонки для отображения
        display_cols = [
            "Где купить", "Цена закупки", "Цена продажи (Маркет)", 
            "Вес 1 шт", "Общий спрос в день", "Влезет в багажник (шт)", 
            "Ваш объем продаж (шт)", "Реально продать в день", "Прибыль в день"
        ]
        
        styled_df = result[display_cols].style.format(precision=1)
        st.dataframe(styled_df, use_container_width=True)
        
        st.info("💡 **Как это работает:** Программа берет общий спрос (из статистики игры) и умножает на вашу долю рынка (ползунок слева). Затем проверяет, влезет ли это в багажник. Итоговая прибыль считается от того количества, которое вы реально сможете продать.")

    st.divider()
    st.subheader("🛠 Ручная корректировка данных")
    st.write("Здесь можно поправить веса, общий спрос или цены. Не забудьте нажать «Сохранить».")
    
    edited_df = st.data_editor(
        df, 
        use_container_width=True, 
        height=600, 
        key="manual_editor",
        column_config={
            "Вес 1 шт": st.column_config.NumberColumn("Вес 1 шт (кг)", min_value=0.001, format="%.3f"),
            "Спрос в день": st.column_config.NumberColumn("Общий спрос в день (шт)", min_value=0, step=1, help="Сколько штук этого товара покупают на маркете за сутки (из статистики игры)")
        }
    )
    
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        save_data()
        st.rerun()
