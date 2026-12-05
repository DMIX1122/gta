import streamlit as st
import pandas as pd
import re
import os

st.set_page_config(page_title="GTA 5 RP: Фарм с учетом спроса", layout="wide")
st.title("📦 Анализ выгоды с учетом спроса и веса")

DATA_FILE = "data.csv"

# --- Настройки багажника ---
st.sidebar.header("⚙️ Настройки")
trunk_capacity = st.sidebar.number_input("Вместимость багажника (кг)", min_value=1.0, value=50.0, step=1.0)
st.sidebar.info("Стандартный багажник в GTA 5 RP.")

# --- Инициализация данных ---
# (Здесь ваш огромный список items, я его пропущу для краткости, он должен остаться таким же)
if 'items' not in st.session_state:
    # ... ваш список items ...
    st.session_state['items'] = ["Набор отверток", "Скотч", "Рация", "Веревка", "Пачка сигарет"] # Пример

if 'shops' not in st.session_state:
    st.session_state['shops'] = [f"24/7 №{i}" for i in range(1, 23)] + ["Заправка LTD", "Амунка"]

# Функция загрузки/создания DataFrame
def load_data():
    # Добавили колонку "Спрос в день"
    expected_columns = ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]
    
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE, index_col=0)
            if "Вес 1 шт" not in df.columns:
                df["Вес 1 шт"] = 1.0
            if "Спрос в день" not in df.columns:
                df["Спрос в день"] = 1.0 # По умолчанию ставим 1 шт в день
        except Exception:
            df = pd.DataFrame(0.0, index=st.session_state['items'], columns=expected_columns)
    else:
        df = pd.DataFrame(0.0, index=st.session_state['items'], columns=expected_columns)
        # Заполняем базовые веса (как было раньше)
        # ...
        # Заполняем базовый спрос (для примера)
        base_demand = {
            "Бинт медицинский": 100, "Пиво Ribwasser": 50, "Кабельная стяжка": 10, 
            "Гитара": 2, "Кошелек": 1, "Парашют": 1, "Набор отверток": 5
        }
        for item, demand in base_demand.items():
            if item in df.index:
                df.loc[item, "Спрос в день"] = demand

    # Гарантируем, что все колонки существуют
    for col in expected_columns:
        if col not in df.columns:
            if col == "Вес 1 шт": df[col] = 1.0
            elif col == "Спрос в день": df[col] = 1.0
            else: df[col] = 0.0
                
    return df[expected_columns]

if 'df' not in st.session_state:
    st.session_state['df'] = load_data()

# Функция для сохранения
def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# --- Вкладки ---
tab_shop, tab_market, tab_analysis = st.tabs([
    "🏪 Ввод цен магазинов", 
    "🛒 Ввод цен Маркета",
    "📈 Анализ и Расчет"
])

# ... (Вкладки 1 и 2 остаются без изменений, там только ввод цен) ...

# ============================================================
# ВКЛАДКА 3: АНАЛИЗ (ИЗМЕНЕН)
# ============================================================
with tab_analysis:
    st.header(f"📈 Анализ выгоды (Багажник: {trunk_capacity} кг)")
    
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    
    shops_df = df[shops_cols].replace(0, pd.NA)
    
    min_prices = shops_df.min(axis=1)
    valid_rows = shops_df.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
    result = pd.DataFrame(index=df.index)
    result["Вес 1 шт"] = df["Вес 1 шт"]
    result["Спрос в день"] = df["Спрос в день"] # <--- НОВОЕ
    result["Где купить"] = best_shop_idx
    result["Цена закупки"] = min_prices
    result["Цена продажи (Маркет)"] = df["Маркет"]
    result["Прибыль с 1 шт"] = result["Цена продажи (Маркет)"] - result["Цена закупки"]
    
    # Считаем, сколько влезет в багажник по весу
    result["Влезет в багажник (шт)"] = (trunk_capacity / result["Вес 1 шт"]).apply(lambda x: int(x) if pd.notnull(x) and x != float('inf') else 0)
    
    # Считаем, сколько реально продать за день
    # Мы берем минимум из того, что влезает в багажник, и того, что готов купить рынок
    result["Можно продать за день"] = result[["Влезет в багажник (шт)", "Спрос в день"]].min(axis=1)
    
    # Прибыль за день (с учетом спроса)
    result["Прибыль в день"] = result["Прибыль с 1 шт"] * result["Можно продать за день"]
    
    result = result.dropna(subset=["Цена закупки", "Цена продажи (Маркет)"])
    
    if result.empty:
        st.warning("Пока нет данных для анализа. Введите цены в магазины и на маркет.")
    else:
        # Сортируем по прибыли В ДЕНЬ
        result = result.sort_values("Прибыль в день", ascending=False)
        result = result[result["Прибыль в день"] > 0]
        
        st.subheader("🏆 Самые выгодные позиции (с учетом спроса)")
        
        # Отображаем колонки
        styled_df = result[["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Спрос в день", "Можно продать за день", "Прибыль в день"]].style.format(precision=1)
        
        st.dataframe(styled_df, use_container_width=True)
        
        st.info("💡 **Как это работает:** Колонка «Можно продать за день» берет минимум из того, сколько влезает в багажник, и того, сколько люди готовы купить на маркете (Спрос). Прибыль в день — это ваш реальный заработок, если вы будете продавать этот товар 24 часа.")

    st.divider()
    st.subheader("🛠 Ручная корректировка данных")
    st.write("Здесь можно поправить веса предметов, указать реальный спрос (сколько штук в день покупают на маркете) или любые цены. Не забудьте нажать «Сохранить».")
    
    edited_df = st.data_editor(
        df, 
        use_container_width=True, 
        height=600, 
        key="manual_editor",
        column_config={
            "Вес 1 шт": st.column_config.NumberColumn("Вес 1 шт (кг)", min_value=0.001, format="%.3f"),
            "Спрос в день": st.column_config.NumberColumn("Спрос в день (шт)", min_value=0, step=1, help="Сколько штук этого товара реально покупают на маркете за сутки")
        }
    )
    
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        save_data()
        st.rerun()
