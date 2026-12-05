import streamlit as st
import pandas as pd
import re
import os
import plotly.express as px
import io

st.set_page_config(page_title="GTA 5 RP: Торговый Терминал", layout="wide")
st.title("📦 Торговый Терминал (Демпинг + Тепловая карта)")

DATA_FILE = "data.csv"
SETTINGS_FILE = "settings.csv"

# --- Функции для сохранения/загрузки настроек ---
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            settings = pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
            return settings
        except Exception:
            pass
    # Значения по умолчанию, если файла нет
    return {"trunk_capacity": 50.0, "market_share": 20}

def save_settings(trunk_capacity, market_share):
    df = pd.DataFrame([{"trunk_capacity": trunk_capacity, "market_share": market_share}])
    df.to_csv(SETTINGS_FILE, index=False)

# Загружаем настройки при старте
settings = load_settings()

# --- Настройки багажника и рынка ---
st.sidebar.header("⚙️ Настройки")

# Используем значения из файла как значения по умолчанию
trunk_capacity = st.sidebar.number_input(
    "Вместимость багажника (кг)", 
    min_value=1.0, 
    value=float(settings.get("trunk_capacity", 50.0)), 
    step=1.0
)
market_share = st.sidebar.slider(
    "Ваша доля рынка (%)", 
    min_value=1, 
    max_value=100, 
    value=int(settings.get("market_share", 20)), 
    step=1
)

# Сохраняем настройки при любом изменении
if trunk_capacity != settings.get("trunk_capacity") or market_share != settings.get("market_share"):
    save_settings(trunk_capacity, market_share)

# --- Инициализация базовых списков ---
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

# Функция загрузки данных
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
        weights = {"Бинт медицинский": 0.02, "Пиво Ribwasser": 0.5, "Dragy": 0.38, "Гитара": 5.0, "Кошелек": 0.3}
        for item, weight in weights.items():
            if item in df.index: df.loc[item, "Вес 1 шт"] = weight
        base_demand = {"Бинт медицинский": 100, "Пиво Ribwasser": 50, "Кабельная стяжка": 10, "Гитара": 2}
        for item, demand in base_demand.items():
            if item in df.index: df.loc[item, "Спрос в день"] = demand
                
    for col in expected_columns:
        if col not in df.columns: df[col] = 0.0 if col not in ["Вес 1 шт", "Спрос в день"] else 1.0
    return df[expected_columns]

if 'df' not in st.session_state:
    st.session_state['df'] = load_data()

def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# --- Вкладки ---
tab_shop, tab_market, tab_dumping, tab_analysis, tab_restore = st.tabs([
    "🏪 Ввод цен", 
    "🛒 Ввод Маркета",
    "📉 Умный Демпинг",
    "🔥 Тепловая карта и Анализ",
    "📤 Восстановление базы"
])

# (Вкладки 1, 2, 3, 4, 5 остаются без изменений, я их скрою для краткости)
# ... (Ваш код для этих вкладок) ...

# ============================================================
# ВКЛАДКА 5: ВОССТАНОВЛЕНИЕ БАЗЫ
# ============================================================
with tab_restore:
    st.header("Восстановление базы данных из CSV")
    st.write("Загрузите ваш файл, и все данные (магазины, маркет, веса) будут восстановлены.")
    
    uploaded_file = st.file_uploader("Выберите файл с данными (.csv)", type="csv")
    
    if uploaded_file is not None:
        try:
            new_df = pd.read_csv(uploaded_file, index_col=0)
            expected_cols = ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]
            
            for col in expected_cols:
                if col not in new_df.columns:
                    if col == "Вес 1 шт": new_df[col] = 1.0
                    elif col == "Спрос в день": new_df[col] = 1.0
                    else: new_df[col] = 0.0
            
            new_df = new_df[expected_cols]
            st.session_state['df'] = new_df
            save_data()
            st.success("✅ База данных успешно восстановлена!")
            st.rerun()
        except Exception as e:
            st.error(f"Ошибка при чтении файла: {e}")
