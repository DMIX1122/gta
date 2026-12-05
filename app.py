import streamlit as st
import pandas as pd
import re
import os

st.set_page_config(page_title="GTA 5 RP: Фарм с учетом веса", layout="wide")
st.title("📦 Анализ выгоды с учетом веса")

DATA_FILE = "data.csv"

# --- Настройки багажника ---
st.sidebar.header("⚙️ Настройки")
trunk_capacity = st.sidebar.number_input("Вместимость багажника (кг)", min_value=1.0, value=50.0, step=1.0)
st.sidebar.info("Стандартный багажник в GTA 5 RP обычно вмещает от 30 до 100 кг. Настройте под свой автомобиль.")

# --- Инициализация данных ---
if 'items' not in st.session_state:
    # Базовый список с весами (взяты примерно из игры)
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
    # Автоматически создаем 22 магазина + Маркет
    st.session_state['shops'] = [f"24/7 №{i}" for i in range(1, 23)] + ["Заправка LTD", "Амунка"]

# Функция загрузки/создания DataFrame
def load_data():
    columns = ["Вес 1 шт"] + st.session_state['shops'] + ["Маркет"]
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE, index_col=0)
        # Проверка на недостающие колонки (если обновили код)
        for col in columns:
            if col not in df.columns:
                if col == "Вес 1 шт":
                    df[col] = 1.0 # По умолчанию 1 кг
                else:
                    df[col] = 0.0
        return df[columns] # Возвращаем в правильном порядке
    else:
        df = pd.DataFrame(0.0, index=st.session_state['items'], columns=columns)
        
        # Прописываем базовые веса (примерные, вы сможете их изменить вручную)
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
            if item in df.index:
                df.loc[item, "Вес 1 шт"] = weight
                
        df.to_csv(DATA_FILE)
        return df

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

# ============================================================
# ВКЛАДКА 1: ВВОД МАГАЗИНОВ
# ============================================================
with tab_shop:
    st.header("Ввод цен магазинов")
    
    shop_select = st.selectbox("Выберите магазин для загрузки:", st.session_state['shops'], key="text_shop")
    
    text_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 450\nСкотч, 230",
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
                save_data()
                st.success(f"Успешно загружено {count} предметов в {shop_select}!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки.")

# ============================================================
# ВКЛАДКА 2: ВВОД МАРКЕТА
# ============================================================
with tab_market:
    st.header("Ввод цен на Маркетплейсе")
    st.write("Цены указываются за 1 штуку.")
    
    market_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 600\nСкотч, 400",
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
                save_data()
                st.success(f"Успешно загружено {count} предметов в Маркет!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки.")

# ============================================================
# ВКЛАДКА 3: АНАЛИЗ
# ============================================================
with tab_analysis:
    st.header(f"📈 Анализ выгоды (Багажник: {trunk_capacity} кг)")
    
    df = st.session_state['df']
    shops_cols = [col for col in df.columns if col not in ["Маркет", "Вес 1 шт"]]
    
    # Считаем цену за 1 шт (если в магазине продаются наборы, нужно будет делить, 
    # но сейчас мы считаем, что цены уже за 1 шт)
    # В реальности, если пачка сигарет стоит 115, а в пачке 12 шт, нужно вводить 115/12.
    # Пока считаем, что в таблице цены за 1 единицу товара.
    
    shops_df = df[shops_cols].replace(0, pd.NA)
    
    min_prices = shops_df.min(axis=1)
    valid_rows = shops_df.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
    result = pd.DataFrame(index=df.index)
    result["Вес 1 шт"] = df["Вес 1 шт"]
    result["Где купить"] = best_shop_idx
    result["Цена закупки"] = min_prices
    result["Цена продажи (Маркет)"] = df["Маркет"]
    result["Прибыль с 1 шт"] = result["Цена продажи (Маркет)"] - result["Цена закупки"]
    
    # --- НОВЫЙ РАСЧЕТ С УЧЕТОМ ВЕСА ---
    # Сколько штук влезет в багажник
    result["Влезет в багажник (шт)"] = (trunk_capacity / result["Вес 1 шт"]).apply(lambda x: int(x) if pd.notnull(x) and x != float('inf') else 0)
    
    # Общая выручка и затраты за рейс
    result["Выручка за рейс"] = result["Цена продажи (Маркет)"] * result["Влезет в багажник (шт)"]
    result["Затраты за рейс"] = result["Цена закупки"] * result["Влезет в багажник (шт)"]
    result["Чистая прибыль за рейс"] = result["Выручка за рейс"] - result["Затраты за рейс"]
    
    # Убираем предметы, по которым нет данных
    result = result.dropna(subset=["Цена закупки", "Цена продажи (Маркет)"])
    
    if result.empty:
        st.warning("Пока нет данных для анализа. Введите цены в магазины и на маркет.")
    else:
        # Сортируем по чистой прибыли за рейс
        result = result.sort_values("Чистая прибыль за рейс", ascending=False)
        # Оставляем только выгодные
        result = result[result["Чистая прибыль за рейс"] > 0]
        
        st.subheader("🏆 Самые выгодные рейсы (Топ по прибыли за багажник)")
        
        # Округляем для красоты
        styled_df = result[["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Влезет в багажник (шт)", "Чистая прибыль за рейс"]].style.format(precision=1)
        
        st.dataframe(styled_df, use_container_width=True)
        
        st.info("💡 **Как читать таблицу:** В колонке «Влезет в багажник» указано максимальное количество предметов, которое можно увезти за один раз. В колонке «Чистая прибыль за рейс» — сколько вы заработаете, продав весь этот груз.")

    st.divider()
    st.subheader("🛠 Ручная корректировка данных")
    st.write("Здесь можно поправить веса предметов или любые цены. Не забудьте нажать «Сохранить».")
    
    edited_df = st.data_editor(
        df, 
        use_container_width=True, 
        height=500, 
        key="manual_editor",
        column_config={
            "Вес 1 шт": st.column_config.NumberColumn("Вес 1 шт (кг)", min_value=0.001, format="%.3f")
        }
    )
    
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        save_data()
        st.rerun()
