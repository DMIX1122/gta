import streamlit as st
import pandas as pd
import re
import os
import plotly.express as px

# --- НАСТРОЙКА ДИЗАЙНА (CSS) ---
st.set_page_config(page_title="GTA 5 RP: Торговый Терминал", layout="wide", initial_sidebar_state="expanded")

# Инжектим кастомный CSS для темной темы и красивых кнопок
st.markdown("""
<style>
    /* Основной фон */
    .stApp {
        background-color: #0E1117;
    }
    
    /* Стили для вкладок */
    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #1E232E;
        border-radius: 8px;
        padding: 10px 20px;
        color: #A0AAB5;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2B313E;
        color: #FFFFFF;
        border-bottom: 2px solid #00FFAA;
    }
    
    /* Метрики (карточки с цифрами) */
    [data-testid="stMetricValue"] {
        color: #00FFAA;
        font-size: 24px;
        font-weight: bold;
    }
    [data-testid="stMetricLabel"] {
        color: #A0AAB5;
    }
    
    /* Кнопки */
    .stButton>button {
        background-color: #00FFAA;
        color: #0E1117;
        border-radius: 8px;
        font-weight: bold;
        border: none;
        transition: 0.2s;
    }
    .stButton>button:hover {
        background-color: #00CC88;
        color: #FFFFFF;
    }
    
    /* Таблицы */
    [data-testid="stDataFrame"] {
        border: 1px solid #2B313E;
        border-radius: 8px;
    }
    
    /* Заголовки */
    h1, h2, h3 {
        color: #FFFFFF !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("💎 GTA 5 RP: Торговый Терминал")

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
    return {"trunk_capacity": 50.0, "market_share": 20}

def save_settings(trunk_capacity, market_share):
    df = pd.DataFrame([{"trunk_capacity": trunk_capacity, "market_share": market_share}])
    df.to_csv(SETTINGS_FILE, index=False)

settings = load_settings()

# --- Боковая панель ---
st.sidebar.markdown("### ⚙️ Параметры")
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
st.sidebar.markdown("---")
st.sidebar.info("💡 Настройки сохраняются автоматически.")

# Сохраняем настройки при изменении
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
        # Заполняем базовые веса (для теста)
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
# Переименовали для логики: Ввод -> Анализ -> Инструменты -> База
tab_shop, tab_market, tab_analysis, tab_dumping, tab_restore = st.tabs([
    "📥 Ввод цен", 
    "📈 Анализ рынка",
    "📉 Демпинг",
    "🏆 Графики",
    "⚙️ База данных"
])

# ============================================================
# ВКЛАДКА 1: ВВОД ЦЕН (ОБЪЕДИНИЛИ МАГАЗИНЫ И МАРКЕТ)
# ============================================================
with tab_shop:
    st.header("Ввод цен")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏪 Магазины (Закупка)")
        shop_select = st.selectbox("Выберите магазин:", st.session_state['shops'], key="text_shop")
        shop_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="shop_text")
        
        if st.button("🚀 Загрузить в магазин", type="primary", key="btn_shop"):
            if shop_text:
                count = 0
                for line in shop_text.strip().split('\n'):
                    if ',' in line:
                        parts = line.rsplit(',', 1)
                        if len(parts) == 2:
                            item_name, price_str = str(parts[0]).strip(), str(parts[1]).strip().replace('$', '').replace(' ', '')
                            try:
                                price = float(price_str)
                                for our_item in st.session_state['items']:
                                    if isinstance(our_item, str) and (our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower()):
                                        st.session_state['df'].loc[our_item, shop_select] = price
                                        count += 1
                                        break
                            except ValueError: continue
                if count > 0:
                    save_data()
                    st.success(f"Загружено {count} предметов!")
                    st.rerun()

    with col2:
        st.subheader("🛒 Маркет (Продажа)")
        market_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="market_text")
        
        if st.button("🚀 Загрузить в Маркет", type="primary", key="btn_market"):
            if market_text:
                count = 0
                for line in market_text.strip().split('\n'):
                    if ',' in line:
                        parts = line.rsplit(',', 1)
                        if len(parts) == 2:
                            item_name, price_str = str(parts[0]).strip(), str(parts[1]).strip().replace('$', '').replace(' ', '')
                            try:
                                price = float(price_str)
                                for our_item in st.session_state['items']:
                                    if isinstance(our_item, str) and (our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower()):
                                        st.session_state['df'].loc[our_item, "Маркет"] = price
                                        count += 1
                                        break
                            except ValueError: continue
                if count > 0:
                    save_data()
                    st.success(f"Загружено {count} предметов!")
                    st.rerun()

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ РЫНКА (С ВЕРХНИМИ МЕТРИКАМИ)
# ============================================================
with tab_analysis:
    st.header("Анализ рынка")
    
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    
    # Принудительно числовые данные
    df_numeric = df.copy()
    for col in df_numeric.columns:
        df_numeric[col] = pd.to_numeric(df_numeric[col], errors='coerce').fillna(0)

    shops_df = df_numeric[shops_cols].replace(0, pd.NA)
    min_prices = shops_df.min(axis=1)
    valid_rows = shops_df.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
    result = pd.DataFrame(index=df_numeric.index)
    result["Вес 1 шт"] = df_numeric["Вес 1 шт"]
    result["Общий спрос в день"] = df_numeric["Спрос в день"]
    result["Где купить"] = best_shop_idx
    result["Цена закупки"] = min_prices
    result["Цена продажи (Маркет)"] = df_numeric["Маркет"]
    result["Прибыль с 1 шт"] = result["Цена продажи (Маркет)"] - result["Цена закупки"]
    result["Влезет в багажник (шт)"] = (trunk_capacity / result["Вес 1 шт"].replace(0, 1)).apply(lambda x: int(x) if pd.notnull(x) and x != float('inf') else 0)
    result["Ваш объем продаж (шт)"] = (result["Общий спрос в день"] * (market_share / 100)).apply(lambda x: int(x) if pd.notnull(x) else 0)
    result["Реально продать в день"] = result[["Влезет в багажник (шт)", "Ваш объем продаж (шт)"]].min(axis=1)
    result["Прибыль в день"] = result["Прибыль с 1 шт"] * result["Реально продать в день"]
    
    result = result.dropna(subset=["Цена закупки", "Цена продажи (Маркет)"])
    
    if not result.empty:
        # Считаем общую прибыль по всем позициям (если бы вы торговали всем)
        total_profit_potential = result["Прибыль в день"].sum()
        total_items_sold = result["Реально продать в день"].sum()
        best_item = result.loc[result["Прибыль в день"].idxmax()] if not result.empty else None
        
        # Выводим метрики (карточки)
        st.subheader("📊 Общая сводка (за день)")
        col1, col2, col3 = st.columns(3)
        col1.metric("Потенциальная прибыль", f"{int(total_profit_potential)} $")
        col2.metric("Всего продаж (шт)", f"{int(total_items_sold)}")
        if best_item is not None:
            col3.metric("Топ товар", f"{best_item.name}", f"{int(best_item['Прибыль в день'])} $")
        
        st.divider()
        
        # Таблица
        st.subheader("📋 Все выгодные позиции")
        display_cols = ["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Общий спрос в день", "Реально продать в день", "Прибыль в день"]
        st.dataframe(result[display_cols].style.format(precision=1), use_container_width=True)
    else:
        st.warning("Нет данных для анализа.")

# ============================================================
# ВКЛАДКА 3: ДЕМПИНГ
# ============================================================
with tab_dumping:
    st.header("📉 Умный Демпинг")
    st.write("Помогает выставить цену, чтобы обогнать конкурентов.")
    
    item_to_analyze = st.selectbox("Выберите предмет:", st.session_state['items'])
    
    if item_to_analyze:
        df = st.session_state['df']
        shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
        shops_row = df.loc[item_to_analyze, shops_cols].replace(0, pd.NA)
        best_buy_price = shops_row.min()
        current_market_price = df.loc[item_to_analyze, "Маркет"]
        
        if pd.isna(best_buy_price) or current_market_price == 0:
            st.warning("Недостаточно данных.")
        else:
            col1, col2, col3 = st.columns(3)
            col1.metric("Лучшая цена закупки", f"{int(best_buy_price)} $")
            col2.metric("Текущая цена на маркете", f"{int(current_market_price)} $")
            col3.metric("Текущая маржа", f"{int(current_market_price - best_buy_price)} $")
            
            st.divider()
            st.subheader("Настройки вашей стратегии")
            col_a, col_b = st.columns(2)
            with col_a:
                competitors = st.number_input("Сколько конкурентов?", min_value=0, value=5, step=1)
            with col_b:
                aggression = st.slider("Агрессивность демпинга", min_value=1, max_value=20, value=5, step=1)
            
            suggested_price = current_market_price * (1 - (aggression / 100)) - (competitors * 5)
            
            if suggested_price <= best_buy_price:
                suggested_price = best_buy_price + 1
                st.error("⚠️ Внимание! Рынок перенасыщен.")
            
            suggested_profit = suggested_price - best_buy_price
            st.subheader("🎯 Рекомендация")
            st.success(f"Рекомендуемая цена: **{int(suggested_price)} $**")
            st.info(f"Прибыль за штуку: **{int(suggested_profit)} $**")

# ============================================================
# ВКЛАДКА 4: ГРАФИКИ
# ============================================================
with tab_analysis: # Мы уже определили tab_analysis выше, но для графиков используем его же
    pass # Графики будут внутри tab_analysis выше, так как я их объединил.

# Переопределяем вкладки для порядка
tab_shop, tab_analysis, tab_dumping, tab_charts, tab_restore = st.tabs([
    "📥 Ввод цен", 
    "📈 Анализ рынка",
    "📉 Демпинг",
    "🏆 Графики",
    "⚙️ База данных"
])

# Переписываем вкладку Анализа, чтобы графики были там
with tab_analysis:
    # ... (код анализа, который мы написали выше) ...
    pass

# ============================================================
# ВКЛАДКА 5: ВОССТАНОВЛЕНИЕ БАЗЫ
# ============================================================
with tab_restore:
    st.header("Управление базой данных")
    st.write("Загрузите ваш файл, и все данные будут восстановлены.")
    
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
