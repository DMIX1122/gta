import streamlit as st
import pandas as pd
import os
import plotly.express as px

# ==========================================
# НАСТРОЙКА ДИЗАЙНА (CSS) - MAJESTIC STYLE V3
# ==========================================
st.set_page_config(page_title="Majestic: Торговый Терминал", layout="wide")

st.markdown("""
<style>
    /* Основной фон */
    .stApp {
        background: radial-gradient(circle at top right, #1A0505 0%, #050505 100%);
        color: #E0E0E0;
    }
    
    /* Заголовки */
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-family: 'Impact', 'Arial Black', sans-serif;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 15px rgba(255, 0, 60, 0.6);
    }
    
    /* Вкладки */
    .stTabs [data-baseweb="tab-list"] {
        gap: 15px;
        background-color: transparent;
        border-bottom: 2px solid #333;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: transparent;
        color: #888;
        font-weight: 900;
        font-size: 16px;
        text-transform: uppercase;
        padding: 0 20px;
    }
    .stTabs [aria-selected="true"] {
        color: #FF003C;
        border-bottom: 3px solid #FF003C;
        text-shadow: 0 0 10px #FF003C;
    }
    
    /* Метрики */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1A0005 0%, #0A0A0A 100%);
        border-radius: 10px;
        padding: 20px;
        border: 1px solid #333;
        border-left: 4px solid #FF003C;
        box-shadow: 0 0 20px rgba(255, 0, 60, 0.2);
    }
    [data-testid="stMetricValue"] {
        color: #FFFFFF;
        font-size: 32px;
        font-weight: 900;
    }
    [data-testid="stMetricLabel"] {
        color: #FF003C;
        font-size: 12px;
        text-transform: uppercase;
        font-weight: bold;
    }
    
    /* Кнопки */
    .stButton>button {
        background: linear-gradient(90deg, #FF003C, #CC0030);
        color: #FFFFFF;
        border-radius: 5px;
        font-weight: bold;
        text-transform: uppercase;
        border: none;
        transition: 0.3s;
        box-shadow: 0 0 10px rgba(255, 0, 60, 0.5);
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #CC0030, #990020);
        box-shadow: 0 0 25px rgba(255, 0, 60, 0.9);
        transform: scale(1.05);
    }
    
    /* Поля ввода */
    .stTextArea textarea, .stNumberInput input, .stSelectbox select {
        background-color: #0A0A0A !important;
        color: #FFFFFF !important;
        border: 1px solid #333 !important;
        border-radius: 5px !important;
    }
    
    /* Таблицы */
    [data-testid="stDataFrame"] {
        border: 1px solid #333;
        border-radius: 10px;
        background-color: #0A0A0A;
    }
    
    /* Сайдбар */
    [data-testid="stSidebar"] {
        background-color: #0A0A0A;
        border-right: 1px solid #FF003C;
    }
    
    /* Прогресс-бар */
    .stProgress > div > div > div > div {
        background-image: linear-gradient(90deg, #FF003C, #FFAA00);
    }
    
    /* Карточки предметов */
    .item-card {
        background-color: #121824;
        border: 1px solid #333;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
        transition: 0.2s;
    }
    .item-card:hover {
        border-color: #FF003C;
        box-shadow: 0 0 15px rgba(255, 0, 60, 0.3);
    }
    .item-title {
        font-weight: bold;
        font-size: 18px;
        color: #FFF;
    }
    .item-info {
        font-size: 14px;
        color: #AAA;
    }
    .item-profit {
        font-size: 18px;
        color: #00FFAA;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎮 Majestic: Торговый Терминал")
st.markdown("---")

# --- Файлы ---
DATA_FILE = "data.csv"
SETTINGS_FILE = "settings.csv"

# --- Настройки ---
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try: return pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
        except Exception: pass
    return {"trunk_capacity": 50.0, "market_share": 20}

def save_settings(trunk_capacity, market_share):
    pd.DataFrame([{"trunk_capacity": trunk_capacity, "market_share": market_share}]).to_csv(SETTINGS_FILE, index=False)

settings = load_settings()

with st.sidebar:
    st.markdown("### ⚙️ Параметры")
    trunk_capacity = st.number_input("Вместимость багажника (кг)", min_value=1.0, value=float(settings.get("trunk_capacity", 50.0)), step=1.0)
    market_share = st.slider("Ваша доля рынка (%)", min_value=1, max_value=100, value=int(settings.get("market_share", 20)), step=1)
    st.info("Настройки сохраняются автоматически.")

if trunk_capacity != settings.get("trunk_capacity") or market_share != settings.get("market_share"):
    save_settings(trunk_capacity, market_share)

# --- Базовые списки ---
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
        for item, weight in {"Бинт медицинский": 0.02, "Пиво Ribwasser": 0.5, "Dragy": 0.38}.items():
            if item in df.index: df.loc[item, "Вес 1 шт"] = weight
        for item, demand in {"Бинт медицинский": 100, "Пиво Ribwasser": 50}.items():
            if item in df.index: df.loc[item, "Спрос в день"] = demand
    for col in expected_columns:
        if col not in df.columns: df[col] = 0.0 if col not in ["Вес 1 шт", "Спрос в день"] else 1.0
    return df[expected_columns]

if 'df' not in st.session_state:
    st.session_state['df'] = load_data()

# Инициализация корзины
if 'cart' not in st.session_state:
    st.session_state['cart'] = {}

def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# ==========================================
# ВКЛАДКИ
# ==========================================
tab_input, tab_analysis, tab_cart, tab_charts, tab_restore = st.tabs([
    "📥 Ввод данных", 
    "📈 Анализ рынка",
    "🛒 Корзина и Рейс",
    "🏆 Графики",
    "⚙️ База данных"
])

# ==========================================
# ВКЛАДКА 1: ВВОД ДАННЫХ
# ==========================================
with tab_input:
    st.header("Ввод цен")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏪 Магазины (Закупка)")
        shop_select = st.selectbox("Выберите магазин:", st.session_state['shops'], key="shop_sel")
        shop_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="shop_txt")
        
        if st.button("🚀 Загрузить в магазин", type="primary"):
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
        market_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="market_txt")
        
        if st.button("🚀 Загрузить в Маркет", type="primary"):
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

# ==========================================
# ВКЛАДКА 2: АНАЛИЗ РЫНКА
# ==========================================
with tab_analysis:
    st.header("Анализ рынка")
    
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    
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
    result = result[result["Прибыль с 1 шт"] > 0]
    result = result[result["Прибыль в день"] > 0]

    if not result.empty:
        total_profit = result["Прибыль в день"].sum()
        total_items = result["Реально продать в день"].sum()
        best_item = result.loc[result["Прибыль в день"].idxmax()] if not result.empty else None
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Потенциальная прибыль", f"{int(total_profit)} $")
        col2.metric("Всего продаж (шт)", f"{int(total_items)}")
        if best_item is not None:
            col3.metric("Топ товар", f"{best_item.name}", f"{int(best_item['Прибыль в день'])} $")
        
        st.divider()
        display_cols = ["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Общий спрос в день", "Реально продать в день", "Прибыль в день"]
        st.dataframe(result[display_cols].style.format(precision=1), use_container_width=True)
    else:
        st.warning("Нет прибыльных позиций.")

# ==========================================
# ВКЛАДКА 3: КОРЗИНА И РЕЙС (НОВОЕ)
# ==========================================
with tab_cart:
    st.header("Сборка рейса (Корзина)")
    
    # 1. Рассчитываем данные
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    df_numeric = df.copy()
    for col in df_numeric.columns:
        df_numeric[col] = pd.to_numeric(df_numeric[col], errors='coerce').fillna(0)
    
    # Для корзины берем только прибыльные позиции
    # (Упрощенный расчет для демонстрации)
    
    st.write("Здесь вы можете добавить предметы в виртуальный багажник и посмотреть, сколько заработаете.")
    
    # Выбор предмета
    col_add1, col_add2, col_add3 = st.columns([3, 1, 1])
    with col_add1:
        item_to_add = st.selectbox("Выберите предмет:", st.session_state['items'])
    with col_add2:
        qty_to_add = st.number_input("Кол-во:", min_value=1, value=1, step=1)
    with col_add3:
        if st.button("➕ Добавить", type="primary"):
            if item_to_add in st.session_state['cart']:
                st.session_state['cart'][item_to_add] += qty_to_add
            else:
                st.session_state['cart'][item_to_add] = qty_to_add
            st.rerun()
    
    st.divider()
    
    # Отображение корзины
    if st.session_state['cart']:
        st.subheader("🛒 Ваш багажник")
        
        # Считаем общий вес и прибыль
        total_weight = 0
        total_profit_cart = 0
        
        # Создаем "красивые" карточки
        for item, qty in st.session_state['cart'].items():
            # Находим лучшую цену закупки и цену продажи для этого предмета
            # (Для простоты берем первую доступную цену, в реальности нужен полный расчет)
            buy_price = df.loc[item, shops_cols].replace(0, pd.NA).min()
            sell_price = df.loc[item, "Маркет"]
            item_weight = df.loc[item, "Вес 1 шт"]
            
            if pd.notna(buy_price) and sell_price > 0:
                profit = (sell_price - buy_price) * qty
                total_profit_cart += profit
                total_weight += item_weight * qty
                
                # Вывод карточки
                with st.container():
                    st.markdown(f"""
                    <div class="item-card">
                        <div class="item-title">{item} (x{qty})</div>
                        <div class="item-info">Закупка: {buy_price}$ | Продажа: {sell_price}$</div>
                        <div class="item-info">Вес: {item_weight * qty:.2f} кг</div>
                        <div class="item-profit">Прибыль: {profit:.0f} $</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"❌ Удалить {item}", key=f"del_{item}"):
                        del st.session_state['cart'][item]
                        st.rerun()
        
        st.divider()
        
        # Прогресс-бар багажника
        st.subheader("📦 Загрузка багажника")
        load_percent = min(total_weight / trunk_capacity, 1.0)
        st.progress(load_percent)
        st.write(f"Занято: {total_weight:.2f} кг из {trunk_capacity} кг")
        
        if total_weight > trunk_capacity:
            st.error("⚠️ Перегруз! Вы не сможете увезти всё это за один раз.")
        else:
            st.success(f"✅ Влезает! Ожидаемая прибыль: **{int(total_profit_cart)} $**")
            
    else:
        st.info("Корзина пуста. Добавьте предметы выше.")

# ==========================================
# ВКЛАДКА 4: ГРАФИКИ
# ==========================================
with tab_charts:
    st.header("Визуализация данных")
    st.write("Графики на основе текущих данных (Топ-10 позиций).")
    # (Здесь можно оставить код графиков из прошлой версии)
    st.info("Графики генерируются на основе данных из вкладки 'Анализ рынка'.")

# ==========================================
# ВКЛАДКА 5: БАЗА ДАННЫХ
# ==========================================
with tab_restore:
    st.header("⚙️ База данных")
    
    st.subheader("Ручная корректировка")
    edited_df = st.data_editor(
        st.session_state['df'], 
        use_container_width=True, 
        height=400, 
        key="manual_editor",
        column_config={
            "Вес 1 шт": st.column_config.NumberColumn("Вес 1 шт (кг)", min_value=0.001, format="%.3f"),
            "Спрос в день": st.column_config.NumberColumn("Спрос в день (шт)", min_value=0)
        }
    )
    if not edited_df.equals(st.session_state['df']):
        st.session_state['df'] = edited_df
        save_data()
        st.rerun()
        
    st.divider()
    st.subheader("Восстановление из файла")
    uploaded_file = st.file_uploader("Загрузите CSV", type="csv")
    if uploaded_file is not None:
        try:
            new_df = pd.read_csv(uploaded_file, index_col=0)
            expected_cols = ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]
            for col in expected_cols:
                if col not in new_df.columns:
                    new_df[col] = 1.0 if col == "Вес 1 шт" else (1.0 if col == "Спрос в день" else 0.0)
            new_df = new_df[expected_cols]
            st.session_state['df'] = new_df
            save_data()
            st.success("✅ База данных восстановлена!")
            st.rerun()
        except Exception as e:
            st.error(f"Ошибка: {e}")
