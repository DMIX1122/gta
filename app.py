import streamlit as st
import pandas as pd
import re
import os
import plotly.express as px

st.set_page_config(page_title="GTA 5 RP: Торговый Терминал", layout="wide")
st.title("📦 Торговый Терминал")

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

# --- Настройки багажника и рынка ---
st.sidebar.header("⚙️ Настройки")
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
    "📊 Анализ и Графики",
    "📤 Восстановление базы"
])

# ============================================================
# ВКЛАДКА 1: ВВОД ЦЕН МАГАЗИНОВ
# ============================================================
with tab_shop:
    st.header("Ввод цен магазинов")
    shop_select = st.selectbox("Выберите магазин:", st.session_state['shops'], key="text_shop")
    text_data = st.text_area("Вставьте текст 'Название, Цена'", height=200, key="shop_text")
    
    if st.button("🚀 Загрузить в магазин", type="primary"):
        if text_data:
            count = 0
            for line in text_data.strip().split('\n'):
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
                st.success(f"Загружено {count} предметов в {shop_select}!")
                st.rerun()

# ============================================================
# ВКЛАДКА 2: ВВОД ЦЕН МАРКЕТА
# ============================================================
with tab_market:
    st.header("Ввод цен Маркета")
    market_data = st.text_area("Вставьте текст 'Название, Цена'", height=200, key="market_text")
    
    if st.button("🚀 Загрузить в Маркет", type="primary"):
        if market_data:
            count = 0
            for line in market_data.strip().split('\n'):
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
                st.success(f"Загружено {count} предметов в Маркет!")
                st.rerun()

# ============================================================
# ВКЛАДКА 3: УМНЫЙ ДЕМПИНГ
# ============================================================
with tab_dumping:
    st.header("📉 Умный Демпинг")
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
# ВКЛАДКА 4: АНАЛИЗ И ГРАФИКИ
# ============================================================
with tab_analysis:
    st.header("📊 Анализ прибыльности")
    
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
    
    if result.empty:
        st.warning("Нет данных для анализа.")
    else:
        plot_data = result[result["Прибыль в день"] > 0].copy()
        
        if not plot_data.empty:
            for col in ["Прибыль с 1 шт", "Реально продать в день", "Прибыль в день"]:
                plot_data[col] = pd.to_numeric(plot_data[col], errors='coerce')
            plot_data = plot_data.dropna(subset=["Прибыль с 1 шт", "Реально продать в день", "Прибыль в день"])
            
            # Сортируем по прибыли и берем топ-10 для графика
            top_data = plot_data.sort_values("Прибыль в день", ascending=False).head(10)
            top_data = top_data.reset_index().rename(columns={'index': 'Предмет'})

            # --- ГРАФИК 1: Столбчатая диаграмма (Топ-10 по прибыли) ---
            st.subheader("🏆 Топ-10 самых прибыльных позиций")
            fig_bar = px.bar(
                top_data,
                x="Прибыль в день",
                y="Предмет",
                orientation='h', # Горизонтальные столбцы (так удобнее читать названия)
                text="Прибыль в день", # Подписи на столбцах
                color="Прибыль в день",
                color_continuous_scale="Viridis",
                labels={"Прибыль в день": "Прибыль в день ($)", "Предмет": ""}
            )
            fig_bar.update_layout(
                height=400,
                plot_bgcolor="#111",
                paper_bgcolor="#111",
                font=dict(color="white"),
                yaxis=dict(autorange="reversed"), # Чтобы самый прибыльный был сверху
                coloraxis_showscale=False # Убираем лишнюю шкалу
            )
            fig_bar.update_traces(texttemplate='%{text:.0f} $', textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True)

            # --- ГРАФИК 2: Точечная диаграмма (Маржа vs Объем) ---
            st.subheader("📊 Соотношение Маржи и Объема продаж")
            st.write("Идеальные товары находятся в правом верхнем углу (высокая маржа и высокий спрос).")
            
            fig_scatter = px.scatter(
                top_data, # Используем тот же топ-10, чтобы не было каши
                x="Прибыль с 1 шт",
                y="Реально продать в день",
                size="Прибыль в день",
                color="Прибыль в день",
                hover_name="Предмет",
                text="Предмет", # Подписываем точки
                labels={
                    "Прибыль с 1 шт": "Маржа с 1 шт ($)",
                    "Реально продать в день": "Объем продаж в день (шт)"
                }
            )
            fig_scatter.update_layout(
                height=500,
                plot_bgcolor="#111",
                paper_bgcolor="#111",
                font=dict(color="white"),
                xaxis=dict(gridcolor="#333"),
                yaxis=dict(gridcolor="#333"),
                coloraxis_showscale=False
            )
            fig_scatter.update_traces(
                textposition='top center',
                marker=dict(line=dict(width=1, color="white"), opacity=0.8)
            )
            st.plotly_chart(fig_scatter, use_container_width=True)

        else:
            st.warning("Все текущие позиции убыточны.")

    st.divider()
    st.subheader("📋 Детальная таблица (все позиции)")
    if not result.empty:
        result = result.sort_values("Прибыль в день", ascending=False)
        result = result[result["Прибыль в день"] > 0]
        display_cols = ["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Общий спрос в день", "Реально продать в день", "Прибыль в день"]
        st.dataframe(result[display_cols].style.format(precision=1), use_container_width=True)

    st.divider()
    st.subheader("🛠 Ручная корректировка")
    edited_df = st.data_editor(
        st.session_state['df'], 
        use_container_width=True, 
        height=400, 
        key="manual_editor",
        column_config={
            "Вес 1 шт": st.column_config.NumberColumn("Вес 1 шт (кг)", min_value=0.001, format="%.3f"),
            "Спрос в день": st.column_config.NumberColumn("Общий спрос в день (шт)", min_value=0)
        }
    )
    if not edited_df.equals(st.session_state['df']):
        st.session_state['df'] = edited_df
        save_data()
        st.rerun()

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
