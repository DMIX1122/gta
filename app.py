import streamlit as st
import pandas as pd
import google.generativeai as genai
from PIL import Image
import io
import re
import json

st.set_page_config(page_title="GTA 5 RP: Цены 24/7", layout="wide")
st.title("🤖 Умный парсинг 24/7 и Анализ Маркета")

# --- API Ключ ИИ ---
st.sidebar.header("Настройки ИИ")
api_key = st.sidebar.text_input("Вставьте ваш Google API Key", type="password")
if api_key:
    genai.configure(api_key=api_key)
else:
    st.sidebar.warning("Введите ключ для работы ИИ.")

# --- Данные ---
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

# Храним данные в виде DataFrame: Индекс - предметы, Колонки: [Магазин_1, ..., Магазин_22, Маркет, Кол-во_в_наборе]
if 'df' not in st.session_state:
    cols = st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]
    st.session_state['df'] = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
    st.session_state['df']['Кол-во_в_наборе'] = 1.0 # По умолчанию везде 1

# Заполняем 9-й магазин (взято с ваших скриншотов)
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
for item, price in data_9.items():
    if item in st.session_state['df'].index:
        st.session_state['df'].loc[item, "24/7 №9"] = float(price)

# Устанавливаем кол-во в наборе для товаров-наборов
st.session_state['df'].loc["Пачка сигарет", "Кол-во_в_наборе"] = 12
st.session_state['df'].loc["Пачка сигар Estancia", "Кол-во_в_наборе"] = 6

# --- Функция распознавания ИИ ---
def parse_image_with_ai(image):
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = """
        Ты — OCR-скрипт для игры GTA 5 RP. На скриншоте магазина 24/7 видны карточки товаров.
        Извлеки название предмета и его цену (только цифры).
        Верни ответ СТРОГО в формате JSON (без markdown-разметки), где ключ — название предмета, а значение — его цена (число).
        Пример: {"Бинт медицинский": 900, "Пиво Ribwasser": 250}
        """
        response = model.generate_content([prompt, image])
        # Очищаем ответ от возможных маркеров кода
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:-3]
        return json.loads(text)
    except Exception as e:
        st.error(f"Ошибка ИИ: {e}")
        return {}

# --- Вкладки ---
tab_ai, tab_analysis = st.tabs(["📸 Загрузка скриншотов (ИИ)", "📈 Анализ и Расчет"])

# ============================================================
# ВКЛАДКА 1: ИИ-ЗАГРУЗКА
# ============================================================
with tab_ai:
    st.header("Распознавание магазина по скриншоту")
    st.write("Загрузите скриншот, выберите магазин, и ИИ сам заполнит таблицу.")
    
    shop_select = st.selectbox("В какой магазин загружаем?", st.session_state['shops'])
    uploaded_file = st.file_uploader("Загрузите скриншот магазина (png, jpg)", type=["png", "jpg", "jpeg"])
    
    if uploaded_file and api_key:
        image = Image.open(uploaded_file)
        st.image(image, caption="Загруженный скриншот", width=400)
        
        if st.button("🚀 Распознать и сохранить", type="primary"):
            with st.spinner("Нейросеть читает цены..."):
                parsed_data = parse_image_with_ai(image)
                
                if parsed_data:
                    count = 0
                    for item_name, price in parsed_data.items():
                        # Ищем предмет в нашей базе (нечеткий поиск)
                        matched_item = None
                        for our_item in st.session_state['items']:
                            if our_item.lower() in item_name.lower() or item_name.lower() in our_item.lower():
                                matched_item = our_item
                                break
                        
                        if matched_item:
                            st.session_state['df'].loc[matched_item, shop_select] = float(price)
                            count += 1
                    
                    st.success(f"Успешно распознано и сохранено {count} предметов в {shop_select}!")
                else:
                    st.warning("Не удалось распознать цены. Попробуйте другой скриншот или сделайте его четче.")

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ
# ============================================================
with tab_analysis:
    st.header("📈 Анализ выгоды")
    
    df = st.session_state['df']
    
    # 1. Вычисляем цену ЗА 1 ШТУКУ для каждого магазина
    shops_cols = st.session_state['shops']
    # Заменяем нули на NaN, чтобы не учитывать пустые магазины
    shops_df = df[shops_cols].replace(0, pd.NA)
    
    # Делим цену на количество в наборе (если количество 0, ставим 1)
    qty = df["Кол-во_в_наборе"].replace(0, 1)
    price_per_unit = shops_df.div(qty, axis=0)
    
    # 2. Находим лучшую цену за 1 шт
    min_prices = price_per_unit.min(axis=1)
    best_shop_idx = price_per_unit.idxmin(axis=1)
    
    # 3. Формируем результат
    result = pd.DataFrame(index=df.index)
    result["Где купить"] = best_shop_idx
    result["Цена за 1 шт (Закупка)"] = min_prices
    result["Цена за 1 шт (Маркет)"] = df["Маркет"]
    
    # Прибыль за 1 шт
    result["Прибыль за 1 шт"] = result["Цена за 1 шт (Маркет)"] - result["Цена за 1 шт (Закупка)"]
    
    # Убираем строки, где нет данных
    result = result.dropna()
    
    if result.empty:
        st.warning("Пока нет данных. Загрузите скриншоты или заполните таблицу вручную ниже.")
    else:
        result = result.sort_values("Прибыль за 1 шт", ascending=False)
        # Оставляем только выгодные
        result = result[result["Прибыль за 1 шт"] > 0]
        
        st.subheader("🏆 Топ прибыльных позиций (с учетом наборов)")
        
        styled_df = result.style.map(
            lambda x: 'background-color: #d4edda; color: #155724',
            subset=["Прибыль за 1 шт"]
        ).format(precision=1)
        
        st.dataframe(styled_df, use_container_width=True)

    st.divider()
    
    # --- Ручная корректировка (если ИИ ошибся) ---
    st.subheader("🛠 Ручная корректировка (как в Excel)")
    st.write("Если ИИ ошибся или нужно ввести данные вручную. Двойной клик по ячейке — редактирование.")
    
    # Настройка колонок
    col_config = {"Кол-во_в_наборе": st.column_config.NumberColumn("В наборе (шт)", min_value=1, step=1)}
    for shop in st.session_state['shops']:
        col_config[shop] = st.column_config.NumberColumn(shop, min_value=0, format="%d $")
    col_config["Маркет"] = st.column_config.NumberColumn("Маркет (за 1 шт)", min_value=0, format="%d $")
    
    # Отображаем редактор
    edited_df = st.data_editor(
        df,
        use_container_width=True,
        height=600,
        column_config=col_config,
        key="manual_editor"
    )
    
    if not edited_df.equals(df):
        st.session_state['df'] = edited_df
        st.rerun()

# Кнопка сброса (на всякий случай)
if st.sidebar.button("Сбросить все данные (кроме 9-ки)"):
    cols = st.session_state['shops'] + ["Маркет", "Кол-во_в_наборе"]
    st.session_state['df'] = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
    st.session_state['df']['Кол-во_в_наборе'] = 1.0
    st.rerun()
