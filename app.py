import streamlit as st
import pandas as pd
import os
import plotly.express as px
import io

# ==========================================
# НАСТРОЙКА ДИЗАЙНА (CSS) - NEON MAJESTIC V13
# ==========================================
st.set_page_config(page_title="Majestic: Торговый Терминал", layout="wide")

st.markdown("""
<style>
    /* Основной фон - темный с легким неоновым градиентом */
    .stApp {
        background: radial-gradient(circle at top right, #1A001A 0%, #050505 100%);
        color: #E0E0E0;
    }
    
    /* Заголовки с неоновым свечением */
    h1, h2, h3 {
        color: #FFFFFF !important;
        font-family: 'Arial Black', Impact, sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 0 0 10px rgba(255, 0, 85, 0.5);
        margin-bottom: 20px;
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
        color: #FF0055;
        border-bottom: 3px solid #FF0055;
        text-shadow: 0 0 15px #FF0055;
    }
    
    /* Метрики */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1A0B1A 0%, #0A0A0A 100%);
        border-radius: 10px;
        padding: 20px;
        border: 1px solid #333;
        border-left: 4px solid #00FFAA;
        box-shadow: 0 0 15px rgba(0, 255, 170, 0.2);
    }
    [data-testid="stMetricValue"] {
        color: #00FFAA;
        font-size: 32px;
        font-weight: 900;
        text-shadow: 0 0 10px rgba(0, 255, 170, 0.3);
    }
    [data-testid="stMetricLabel"] {
        color: #888;
        font-size: 12px;
        text-transform: uppercase;
        font-weight: bold;
    }
    
    /* Кнопки */
    .stButton>button {
        background: linear-gradient(90deg, #FF0055, #CC0044);
        color: #FFFFFF;
        border-radius: 5px;
        font-weight: bold;
        text-transform: uppercase;
        border: none;
        transition: 0.3s;
        box-shadow: 0 0 10px rgba(255, 0, 85, 0.5);
        width: 100%;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #CC0044, #990033);
        box-shadow: 0 0 25px rgba(255, 0, 85, 0.9);
        transform: scale(1.02);
    }
    
    /* Поля ввода */
    .stTextArea textarea, .stNumberInput input, .stSelectbox select {
        background-color: #0A0A0A !important;
        color: #FFFFFF !important;
        border: 1px solid #333 !important;
        border-radius: 5px !important;
    }
    
    /* Сайдбар */
    [data-testid="stSidebar"] {
        background-color: #0A0A0A;
        border-right: 1px solid #FF0055;
    }
    
    /* Прогресс-бар */
    .stProgress > div > div > div > div {
        background-image: none;
        background-color: #00FFAA;
    }
    
    /* Карточки товаров (Витрина) */
    .item-card {
        background-color: #121824;
        border: 1px solid #333;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 15px;
        transition: 0.2s;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .item-card:hover {
        border-color: #FF0055;
        box-shadow: 0 0 20px rgba(255, 0, 85, 0.4);
        transform: translateY(-2px);
    }
    .item-title {
        font-weight: bold;
        font-size: 18px;
        color: #FFF;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .item-info {
        font-size: 13px;
        color: #AAA;
        margin-bottom: 2px;
    }
    .item-profit {
        font-size: 20px;
        color: #00FFAA;
        font-weight: bold;
        margin-top: 10px;
        text-shadow: 0 0 8px rgba(0, 255, 170, 0.4);
    }
    
    /* Стили для плана рейсов */
    .trip-header {
        color: #FFFFFF;
        font-size: 20px;
        font-weight: 900;
        text-transform: uppercase;
        margin-top: 20px;
        margin-bottom: 10px;
        border-bottom: 2px solid #FF0055;
        padding-bottom: 5px;
    }
    .trip-item {
        background-color: #121824;
        padding: 12px;
        margin-bottom: 8px;
        border-left: 3px solid #00FFAA;
        border-radius: 0 5px 5px 0;
    }
    .trip-item-shop {
        color: #FF0055;
        font-weight: bold;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)

st.title("Majestic: Торговый Терминал")

# --- Файлы ---
DATA_FILE = "data.csv"
SETTINGS_FILE = "settings.csv"

# --- Настройки ---
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try: return pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
        except Exception: pass
    return {"trunk_capacity": 50.0, "market_share": 20, "budget": 50000}

def save_settings(trunk_capacity, market_share, budget):
    pd.DataFrame([{"trunk_capacity": trunk_capacity, "market_share": market_share, "budget": budget}]).to_csv(SETTINGS_FILE, index=False)

settings = load_settings()

with st.sidebar:
    st.markdown("### ПАРАМЕТРЫ")
    trunk_capacity = st.number_input("Вместимость багажника (кг)", min_value=1.0, value=float(settings.get("trunk_capacity", 50.0)), step=1.0)
    market_share = st.slider("Доля рынка (%)", min_value=1, max_value=100, value=int(settings.get("market_share", 20)), step=1)
    budget = st.number_input("Бюджет на закупку ($)", min_value=0, value=int(settings.get("budget", 50000)), step=1000)
    st.info("Настройки сохраняются автоматически.")

if (trunk_capacity != settings.get("trunk_capacity") or 
    market_share != settings.get("market_share") or 
    budget != settings.get("budget")):
    save_settings(trunk_capacity, market_share, budget)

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

if 'cart' not in st.session_state:
    st.session_state['cart'] = {}

def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

# ==========================================
# ВКЛАДКИ
# ==========================================
tab_input, tab_analysis, tab_cart, tab_charts, tab_restore = st.tabs([
    "ВВОД ДАННЫХ", 
    "АНАЛИЗ РЫНКА",
    "СБОРКА РЕЙСА",
    "ГРАФИКИ",
    "БАЗА ДАННЫХ"
])

# ==========================================
# ВКЛАДКА 1: ВВОД ДАННЫХ
# ==========================================
with tab_input:
    st.header("Ввод цен")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("МАГАЗИНЫ (ЗАКУПКА)")
        shop_select = st.selectbox("Выберите магазин:", st.session_state['shops'], key="shop_sel")
        shop_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="shop_txt")
        if st.button("ЗАГРУЗИТЬ В МАГАЗИН", type="primary"):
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
                    save_data(); st.success(f"Загружено {count} предметов!"); st.rerun()

    with col2:
        st.subheader("МАРКЕТ (ПРОДАЖА)")
        market_text = st.text_area("Вставьте текст 'Название, Цена'", height=250, key="market_txt")
        if st.button("ЗАГРУЗИТЬ В МАРКЕТ", type="primary"):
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
                    save_data(); st.success(f"Загружено {count} предметов!"); st.rerun()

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
    if not valid_rows.empty:
        best_shop_idx = valid_rows.idxmin(axis=1)
    else:
        best_shop_idx = pd.Series(index=shops_df.index, dtype='object')
    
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
        col1.metric("ПОТЕНЦИАЛЬНАЯ ПРИБЫЛЬ", f"{int(total_profit)} $")
        col2.metric("ВСЕГО ПРОДАЖ (ШТ)", f"{int(total_items)}")
        if best_item is not None:
            col3.metric("ТОП ТОВАР", f"{best_item.name}", f"{int(best_item['Прибыль в день'])} $")
        
        st.divider()
        display_cols = ["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Общий спрос в день", "Реально продать в день", "Прибыль в день"]
        st.dataframe(result[display_cols].style.format(precision=1), use_container_width=True)
    else:
        st.warning("Нет прибыльных позиций.")

# ==========================================
# ВКЛАДКА 3: КОРЗИНА И РЕЙС
# ==========================================
with tab_cart:
    st.header("Сборка рейса")
    
    col_shop, col_cart = st.columns([1, 1])
    
    with col_shop:
        st.subheader("ТОП-10 ДЛЯ ЗАКУПКИ")
        
        if 'result' in locals() and not result.empty:
            top_items = result.sort_values("Прибыль в день", ascending=False).head(10)
            
            for index, row in top_items.iterrows():
                st.markdown(f"""
                <div class="item-card">
                    <div class="item-title">{index}</div>
                    <div class="item-info">Магазин: <span style="color: #FF0055;">{row['Где купить']}</span></div>
                    <div class="item-info">Закупка: {row['Цена закупки']}$ | Продажа: {row['Цена продажи (Маркет)']}$</div>
                    <div class="item-info">Можно продать: {int(row['Реально продать в день'])} шт/день</div>
                    <div class="item-profit">+{int(row['Прибыль в день'])} $ в день</div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"ДОБАВИТЬ {index}", key=f"add_{index}"):
                    if index in st.session_state['cart']:
                        st.session_state['cart'][index] += 1
                    else:
                        st.session_state['cart'][index] = 1
                    st.rerun()
            
            # --- НОВЫЙ БЛОК: Другие выгодные позиции ---
            st.divider()
            st.subheader("ДРУГИЕ ВЫГОДНЫЕ ПОЗИЦИИ (Топ-20)")
            
            # Берем позиции с 11 по 20
            other_items = result.sort_values("Прибыль в день", ascending=False).iloc[10:20]
            
            for index, row in other_items.iterrows():
                st.markdown(f"""
                <div class="item-card" style="opacity: 0.8;">
                    <div class="item-title" style="font-size: 14px;">{index}</div>
                    <div class="item-info">Магазин: <span style="color: #FF0055;">{row['Где купить']}</span></div>
                    <div class="item-info">Прибыль: +{int(row['Прибыль в день'])} $/день</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"ДОБАВИТЬ {index}", key=f"add_other_{index}"):
                    if index in st.session_state['cart']:
                        st.session_state['cart'][index] += 1
                    else:
                        st.session_state['cart'][index] = 1
                    st.rerun()

    with col_cart:
        st.subheader("ПЛАН РЕЙСОВ")
        
        if st.button("АВТО-СБОРКА РЕЙСОВ", type="primary"):
            st.session_state['cart'] = {}
            remaining_budget = budget
            
            sorted_result = result.sort_values("Прибыль в день", ascending=False)
            
            for index, row in sorted_result.iterrows():
                if remaining_budget <= 0:
                    break
                    
                item_buy_price = row["Цена закупки"]
                daily_demand = int(row["Реально продать в день"])
                
                if item_buy_price <= 0 or daily_demand <= 0:
                    continue
                
                max_by_budget = int(remaining_budget // item_buy_price)
                qty_to_buy = min(daily_demand, max_by_budget)
                
                if qty_to_buy > 0:
                    st.session_state['cart'][index] = qty_to_buy
                    remaining_budget -= qty_to_buy * item_buy_price
                    
            st.success(f"План составлен! Остаток: {int(remaining_budget)} $")
            st.rerun()
            
        st.markdown("---")
        
        if st.session_state['cart']:
            items_to_ship = []
            for item, qty in st.session_state['cart'].items():
                if 'result' in locals() and item in result.index:
                    items_to_ship.append({
                        "name": item,
                        "qty": qty,
                        "weight": result.loc[item, "Вес 1 шт"],
                        "buy_price": result.loc[item, "Цена закупки"],
                        "total_weight": result.loc[item, "Вес 1 шт"] * qty,
                        "total_cost": result.loc[item, "Цена закупки"] * qty,
                        "shop": result.loc[item, "Где купить"]
                    })
            
            items_to_ship.sort(key=lambda x: x["total_weight"], reverse=True)
            
            trips = []
            current_trip = []
            current_weight = 0
            
            for item in items_to_ship:
                if item["weight"] > trunk_capacity:
                    trips.append({"items": [item], "weight": item["total_weight"]})
                    continue
                    
                if current_weight + item["total_weight"] <= trunk_capacity:
                    current_trip.append(item)
                    current_weight += item["total_weight"]
                else:
                    if current_trip:
                        trips.append({"items": current_trip, "weight": current_weight})
                    current_trip = [item]
                    current_weight = item["total_weight"]
            
            if current_trip:
                trips.append({"items": current_trip, "weight": current_weight})
            
            for i, trip in enumerate(trips):
                st.markdown(f"<div class='trip-header'>РЕЙС {i+1} ({trip['weight']:.1f} кг)</div>", unsafe_allow_html=True)
                
                trip_cost = 0
                trip_profit = 0
                
                for item in trip["items"]:
                    buy_price = item["buy_price"]
                    sell_price = result.loc[item["name"], "Цена продажи (Маркет)"]
                    profit = (sell_price - buy_price) * item["qty"]
                    
                    trip_cost += item["total_cost"]
                    trip_profit += profit
                    
                    st.markdown(f"""
                    <div class="trip-item">
                        <div style="font-weight: bold; color: #FFF;">{item['name']} — {item['qty']} шт.</div>
                        <div class="trip-item-shop">КУПИТЬ В: {item['shop']}</div>
                        <div style="font-size: 12px; color: #888;">Вес: {item['total_weight']:.2f} кг | Закупка: {int(item['total_cost'])} $ | Прибыль: +{int(profit)} $</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown(f"**ИТОГО: {int(trip_profit)} $**")
                st.markdown("---")
                
            if st.button("ОЧИСТИТЬ ПЛАН"):
                st.session_state['cart'] = {}
                st.rerun()
        else:
            st.info("План рейсов пуст.")

# ==========================================
# ВКЛАДКА 4: ГРАФИКИ
# ==========================================
with tab_charts:
    st.header("Графики")
    
    if 'result' in locals() and not result.empty:
        plot_data = result[result["Прибыль в день"] > 0].copy()
        
        if not plot_data.empty:
            numeric_cols = ["Прибыль с 1 шт", "Реально продать в день", "Прибыль в день"]
            for col in numeric_cols:
                plot_data[col] = pd.to_numeric(plot_data[col], errors='coerce')
            plot_data = plot_data.dropna(subset=numeric_cols)
            
            top_data = plot_data.sort_values("Прибыль в день", ascending=False)
            top_data = top_data.reset_index().rename(columns={'index': 'Предмет'})

            fig_bar = px.bar(
                top_data.head(20),
                x="Прибыль в день",
                y="Предмет",
                orientation='h',
                text="Прибыль в день",
                color="Прибыль в день",
                color_continuous_scale=["#222", "#FF0055"] # Черный-малиновый
            )
            fig_bar.update_layout(
                height=600,
                plot_bgcolor="#050505",
                paper_bgcolor="#050505",
                font=dict(color="white"),
                yaxis=dict(autorange="reversed"),
                coloraxis_showscale=False
            )
            fig_bar.update_traces(texttemplate='%{text:.0f} $', textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.warning("Нет данных.")
    else:
        st.warning("Сначала заполните данные.")

# ==========================================
# ВКЛАДКА 5: БАЗА ДАННЫХ
# ==========================================
with tab_restore:
    st.header("База данных")
    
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
            st.success("База данных восстановлена!")
            st.rerun()
        except Exception as e:
            st.error(f"Ошибка: {e}")
