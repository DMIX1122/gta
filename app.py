import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("🛒 Ввод цен 24/7 и Анализ Маркета")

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

# Храним данные в виде словаря: {'24/7 №1': {'Пиво': 250, ...}, ...}
if 'data' not in st.session_state:
    st.session_state['data'] = {shop: {} for shop in st.session_state['shops']}
    # Заранее забиваем 9-й магазин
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
    st.session_state['data']["24/7 №9"] = data_9

# Цены на маркете (отдельно)
if 'market_prices' not in st.session_state:
    st.session_state['market_prices'] = {item: 0 for item in st.session_state['items']}

# --- Вкладки ---
tab_input, tab_analysis = st.tabs(["⚡ Ввод цен в магазин", "📈 Анализ прибыли"])

# ============================================================
# ВКЛАДКА 1: ВВОД ПО МАГАЗИНУ
# ============================================================
with tab_input:
    st.header("Быстрый ввод по магазину")
    
    # Выбор магазина
    selected_shop = st.selectbox("Выберите магазин для ввода цен:", st.session_state['shops'])
    
    st.write(f"Вводите цены для **{selected_shop}**. (0 = нет в наличии/не знаете)")
    
    # Загружаем текущие данные для магазина
    current_prices = st.session_state['data'][selected_shop]
    
    # Сетка для ввода (4 колонки)
    cols = st.columns(4)
    input_values = {}
    
    for i, item in enumerate(st.session_state['items']):
        col_idx = i % 4
        with cols[col_idx]:
            val = current_prices.get(item, 0)
            input_values[item] = st.number_input(
                label=item, 
                min_value=0, 
                value=int(val), 
                step=1, 
                key=f"input_{selected_shop}_{item}"
            )
            
    # Кнопка сохранения
    if st.button("💾 Сохранить цены для этого магазина", type="primary"):
        # Обновляем данные в памяти
        for item, val in input_values.items():
            if val > 0:
                st.session_state['data'][selected_shop][item] = val
            else:
                # Если 0, удаляем, чтобы не мешало
                if item in st.session_state['data'][selected_shop]:
                    del st.session_state['data'][selected_shop][item]
        st.success(f"Цены для {selected_shop} успешно сохранены!")
        st.rerun()

    st.divider()
    st.subheader("Загрузка цен на маркет")
    st.write("Введите цены продажи на маркете (вводите только те, которые актуальны).")
    
    with st.form("market_form"):
        market_cols = st.columns(4)
        market_input = {}
        for i, item in enumerate(st.session_state['items']):
            col_idx = i % 4
            with market_cols[col_idx]:
                val = st.session_state['market_prices'].get(item, 0)
                market_input[item] = st.number_input(
                    f"Маркет: {item}", 
                    min_value=0, 
                    value=int(val), 
                    step=1, 
                    key=f"mkt_{item}"
                )
        
        if st.form_submit_button("💾 Сохранить цены маркета"):
            for item, val in market_input.items():
                st.session_state['market_prices'][item] = val
            st.success("Цены маркета сохранены!")
            st.rerun()

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ
# ============================================================
with tab_analysis:
    st.header("Анализ: Где закупаться выгоднее?")
    
    # Собираем данные в таблицу для анализа
    analysis_data = []
    
    for item in st.session_state['items']:
        # Ищем минимальную цену среди магазинов
        best_price = float('inf')
        best_shop = "-"
        
        for shop in st.session_state['shops']:
            price = st.session_state['data'][shop].get(item, 0)
            if 0 < price < best_price:
                best_price = price
                best_shop = shop
        
        market_price = st.session_state['market_prices'].get(item, 0)
        
        # Если нашли закупку и есть цена маркета
        if best_price != float('inf') and market_price > 0:
            profit = market_price - best_price
            analysis_data.append({
                "Предмет": item,
                "Где купить": best_shop,
                "Цена закупки": best_price,
                "Цена на Маркете": market_price,
                "Прибыль": profit
            })
    
    if not analysis_data:
        st.warning("Пока нет данных для анализа. Заполните хотя бы один магазин и цены на маркет.")
    else:
        df_result = pd.DataFrame(analysis_data)
        # Фильтруем только выгодные
        df_result = df_result[df_result["Прибыль"] > 0]
        df_result = df_result.sort_values("Прибыль", ascending=False)
        
        st.subheader("🏆 Топ самых выгодных предложений")
        
        # Стилизация
        styled_df = df_result.style.map(
            lambda x: 'background-color: #d4edda; color: #155724' if x > 0 else 'background-color: #f8d7da; color: #721c24',
            subset=["Прибыль"]
        ).format({"Цена закупки": "{:.0f} $", "Цена на Маркете": "{:.0f} $", "Прибыль": "{:.0f} $"})
        
        st.dataframe(styled_df, use_container_width=True, height=600)
