import streamlit as st
import pandas as pd
import re

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("📸 Ввод данных 24/7")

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

if 'df' not in st.session_state:
    cols = st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]
    st.session_state['df'] = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
    st.session_state['df']['Кол-во_в_наборе'] = 1.0

    # Данные 9-ки
    data_9 = {
        "Набор отверток": 450, "Скотч": 230, "Рация": 3110, "Веревка": 250, "Пачка сигарет": 115, 
        "Дверной замок": 3803, "Пачка сигар Estancia": 425, "Бонг": 2000
    }
    for item, price in data_9.items():
        if item in st.session_state['df'].index:
            st.session_state['df'].loc[item, "24/7 №9"] = float(price)

# --- Вкладки ---
tab_text, tab_analysis = st.tabs(["⌨️ Быстрый ввод (Текст)", "📈 Анализ и Расчет"])

# ============================================================
# ВКЛАДКА 1: БЫСТРЫЙ ТЕКСТОВЫЙ ВВОД
# ============================================================
with tab_text:
    st.header("Массовый ввод из текста")
    st.write("Вставьте сюда данные, которые я пришлю в ответ на ваш скриншот.")
    
    shop_select = st.selectbox("Выберите магазин для загрузки:", st.session_state['shops'], key="text_shop")
    
    text_data = st.text_area(
        "Вставьте сюда текст в формате 'Название, Цена'", 
        height=300,
        placeholder="Набор отверток, 450\nСкотч, 230\nРация, 3110"
    )
    
    if st.button("🚀 Загрузить данные в базу", type="primary"):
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
                            
                            # Безопасный поиск совпадений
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
                st.success(f"Успешно загружено {count} предметов в {shop_select}!")
                st.rerun()
            else:
                st.warning("Не удалось распознать ни одной строки. Проверьте формат.")
        else:
            st.warning("Поле пустое.")

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ
# ============================================================
with tab_analysis:
    st.header("📈 Анализ выгоды")
    df = st.session_state['df']
    shops_cols = st.session_state['shops']
    
    # 1. Берем только колонки магазинов и заменяем нули на NaN
    shops_df = df[shops_cols].replace(0, pd.NA)
    
    # 2. Делим на количество в наборе (если 0, ставим 1)
    qty = df["Кол-во_в_наборе"].replace(0, 1)
    price_per_unit = shops_df.div(qty, axis=0)
    
    # 3. Считаем минимум только для строк, где есть хотя бы одно число
    # Метод min(axis=1) по умолчанию игнорирует NaN, поэтому это безопасно
    min_prices = price_per_unit.min(axis=1)
    
    # 4. Ищем магазин с минимальной ценой.
    # Для этого используем idxmin, но оборачиваем в проверку:
    # если в строке все NaN, idxmin выдаст ошибку. Поэтому считаем только для валидных строк.
    valid_rows = price_per_unit.dropna(how='all')
    best_shop_idx = valid_rows.idxmin(axis=1)
    
    # 5. Собираем результат
    result = pd.DataFrame(index=df.index)
    result["Где купить"] = best_shop_idx
    result["Цена за 1 шт (Закупка)"] = min_prices
    result["Цена за 1 шт (Маркет)"] = df["Маркет"]
    result["Прибыль за 1 шт"] = result["Цена за 1 шт (Маркет)"] - result["Цена за 1 шт (Закупка)"]
    
    # Убираем строки, где нет данных (либо нет цены в магазинах, либо нет цены на маркете)
    result = result.dropna()
    
    if result.empty:
        st.warning("Пока нет данных для анализа. Введите цены хотя бы в один магазин и на маркет.")
    else:
        result = result.sort_values("Прибыль за 1 шт", ascending=False)
        result = result[result["Прибыль за 1 шт"] > 0]
        st.subheader("🏆 Топ прибыльных позиций")
        st.dataframe(result.style.format(precision=1), use_container_width=True)

    st.divider()
    st.subheader("🛠 Ручная корректировка")
    edited_df = st.data_editor(df, use_container_width=True, height=500, key="manual_editor")
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        st.rerun()
