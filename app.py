import streamlit as st
import pandas as pd
import os
import plotly.express as px
import io
import asyncio
from mj_api import MajesticApi, Server

# ==========================================
# НАСТРОЙКА ДИЗАЙНА (CSS) - MAJESTIC LANDING STYLE
# ==========================================
st.set_page_config(page_title="Majestic: Торговый Терминал", layout="wide", initial_sidebar_state="expanded")

# Фоновое изображение (замените URL на свое, если нужно)
# Используем картинку ночного города с unsplash
BG_URL = "https://images.unsplash.com/photo-1519501025264-65ba15a82390?q=80&w=1920&auto=format&fit=crop"

st.markdown(f"""
<style>
    /* Основной фон с картинкой и затемнением */
    .stApp {{
        background: linear-gradient(rgba(0, 0, 0, 0.8), rgba(0, 0, 0, 0.9)), url("{BG_URL}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #E0E0E0;
    }}
    
    /* Заголовки */
    h1, h2, h3 {{
        color: #FFFFFF !important;
        font-family: 'Impact', 'Arial Black', sans-serif;
        text-transform: uppercase;
        letter-spacing: 2px;
        text-shadow: 0 0 15px rgba(255, 0, 60, 0.6);
    }}
    
    /* Вкладки */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background-color: rgba(10, 10, 10, 0.8);
        padding: 10px;
        border-radius: 10px;
        backdrop-filter: blur(10px);
        border: 1px solid #333;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        background-color: transparent;
        color: #888;
        font-weight: 900;
        font-size: 15px;
        text-transform: uppercase;
        padding: 0 20px;
        border-radius: 5px;
    }}
    .stTabs [aria-selected="true"] {{
        color: #FFFFFF;
        background-color: #E50000;
        box-shadow: 0 0 15px rgba(229, 0, 0, 0.5);
    }}
    
    /* Метрики */
    [data-testid="stMetric"] {{
        background: rgba(17, 17, 17, 0.8);
        backdrop-filter: blur(10px);
        border-radius: 10px;
        padding: 20px;
        border: 1px solid #333;
        border-left: 4px solid #E50000;
    }}
    [data-testid="stMetricValue"] {{
        color: #FFFFFF;
        font-size: 32px;
        font-weight: 900;
    }}
    [data-testid="stMetricLabel"] {{
        color: #E50000;
        font-size: 12px;
        text-transform: uppercase;
        font-weight: bold;
    }}
    
    /* Кнопки */
    .stButton>button {{
        background: linear-gradient(90deg, #E50000, #990000);
        color: #FFFFFF;
        border-radius: 5px;
        font-weight: bold;
        text-transform: uppercase;
        border: none;
        transition: 0.3s;
        box-shadow: 0 0 10px rgba(229, 0, 0, 0.3);
        width: 100%;
    }}
    .stButton>button:hover {{
        background: linear-gradient(90deg, #FF1A1A, #CC0000);
        box-shadow: 0 0 25px rgba(229, 0, 0, 0.8);
        transform: scale(1.02);
    }}
    
    /* Поля ввода */
    .stTextArea textarea, .stNumberInput input, .stSelectbox select {{
        background-color: rgba(10, 10, 10, 0.8) !important;
        color: #FFFFFF !important;
        border: 1px solid #333 !important;
        border-radius: 5px !important;
    }}
    
    /* Сайдбар */
    [data-testid="stSidebar"] {{
        background-color: rgba(5, 5, 5, 0.95);
        border-right: 1px solid #E50000;
        backdrop-filter: blur(10px);
    }}
    
    /* Карточки товаров (Витрина) */
    .item-card {{
        background-color: rgba(17, 17, 17, 0.9);
        border: 1px solid #333;
        border-left: 3px solid #E50000;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 15px;
        transition: 0.2s;
        display: flex;
        align-items: center;
        gap: 15px;
    }}
    .item-card:hover {{
        background-color: rgba(30, 30, 30, 0.9);
        border-color: #E50000;
        box-shadow: 0 0 20px rgba(229, 0, 0, 0.3);
        transform: translateY(-2px);
    }}
    .item-image {{
        width: 60px;
        height: 60px;
        object-fit: contain;
        border-radius: 5px;
        background: #000;
    }}
    .item-content {{
        flex-grow: 1;
    }}
    .item-title {{
        font-weight: bold;
        font-size: 18px;
        color: #FFF;
        text-transform: uppercase;
        margin-bottom: 5px;
    }}
    .item-info {{
        font-size: 13px;
        color: #AAA;
        margin-bottom: 2px;
    }}
    .item-profit {{
        font-size: 20px;
        color: #00FFAA;
        font-weight: bold;
        margin-top: 5px;
    }}
    
    /* Контейнер корзины */
    .cart-container {{
        background-color: rgba(10, 10, 10, 0.9);
        border: 2px solid #E50000;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 0 30px rgba(229, 0, 0, 0.2);
        backdrop-filter: blur(10px);
    }}
    
    /* Стили для плана рейсов */
    .trip-header {{
        color: #FFFFFF;
        font-size: 20px;
        font-weight: 900;
        text-transform: uppercase;
        margin-top: 20px;
        margin-bottom: 10px;
        border-bottom: 2px solid #E50000;
        padding-bottom: 5px;
    }}
    .trip-item {{
        background-color: rgba(17, 17, 17, 0.9);
        padding: 12px;
        margin-bottom: 8px;
        border-left: 3px solid #00FFAA;
        border-radius: 0 5px 5px 0;
    }}
    .trip-item-shop {{
        color: #E50000;
        font-weight: bold;
        font-size: 14px;
    }}
</style>
""", unsafe_allow_html=True)

st.title("🎮 Majestic: Торговый Терминал")
st.markdown("---")

# --- Файлы ---
DATA_FILE = "data.csv"
SETTINGS_FILE = "settings.csv"
HISTORY_FILE = "price_history.csv"

# --- Функции и Инициализация ---
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try: return pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
        except Exception: pass
    return {"trunk_capacity": 50.0, "market_share": 20, "budget": 50000}

def save_settings(trunk_capacity, market_share, budget):
    pd.DataFrame([{"trunk_capacity": trunk_capacity, "market_share": market_share, "budget": budget}]).to_csv(SETTINGS_FILE, index=False)

settings = load_settings()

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

if 'delivered_today' not in st.session_state:
    st.session_state['delivered_today'] = {}

def save_data():
    st.session_state['df'].to_csv(DATA_FILE)

def norm(s: str) -> str:
    return (str(s).lower().replace("ё", "е").replace("  ", " ").strip())

# Функция для получения картинки (заглушка)
def get_item_image(item_name):
    # В реальности здесь можно сопоставлять названия с иконками
    # Пока используем универсальную картинку или эмодзи
    return "https://cdn-icons-png.flaticon.com/512/1170/1170678.png" # Коробка

# --- САЙДБАР ---
with st.sidebar:
    st.markdown("### ⚙️ Параметры")
    trunk_capacity = st.number_input("Вместимость багажника (кг)", min_value=1.0, value=float(settings.get("trunk_capacity", 50.0)), step=1.0)
    market_share = st.slider("Ваша доля рынка (%)", min_value=1, max_value=100, value=int(settings.get("market_share", 20)), step=1)
    budget = st.number_input("Ваш бюджет на закупку ($)", min_value=0, value=int(settings.get("budget", 50000)), step=1000)
    st.info("Настройки сохраняются автоматически.")
    
    if (trunk_capacity != settings.get("trunk_capacity") or 
        market_share != settings.get("market_share") or 
        budget != settings.get("budget")):
        save_settings(trunk_capacity, market_share, budget)

    # --- БЛОК СИНХРОНИЗАЦИИ ЦЕН ---
    st.markdown("---")
    st.markdown("### 🔄 Синхронизация с маркетом")
    
    if 'majestic_api_key' not in st.session_state:
        st.session_state['majestic_api_key'] = ""
        
    api_key_input = st.text_input(
        "API-ключ Majestic", 
        type="password", 
        value=st.session_state['majestic_api_key'],
        help="Ключ выдается на id.majestic-rp.ru/api"
    )
    if api_key_input != st.session_state['majestic_api_key']:
        st.session_state['majestic_api_key'] = api_key_input
        
    # ВЫБОР ЦЕНЫ
    price_field_sidebar = st.radio(
        "Какую цену из API писать в базу:",
        ["Минимальная", "Средняя", "Максимальная"],
        horizontal=True,
        help="Мин — консервативно; средняя часто искажена мусорными лотами."
    )
    st.session_state['price_field_sidebar'] = price_field_sidebar
    
    if st.button("🔄 Обновить цены с маркета", type="primary"):
        if not st.session_state['majestic_api_key']:
            st.error("Введите API-ключ!")
        else:
            with st.spinner("Запрашиваем данные с маркета..."):
                try:
                    async def fetch_and_save_history():
                        api = MajesticApi(st.session_state['majestic_api_key'], Server.MEMPHIS)
                        stats = await api.marketplace.items()
                        
                        items_list = stats.items if hasattr(stats, 'items') else []
                        if not items_list:
                            return 0, "API вернул пустой список"
                        
                        now_str = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
                        history_records = []
                        updated_count = 0
                        
                        our_norm = {norm(name): name for name in st.session_state['items']}
                        
                        for item in items_list:
                            item_name = getattr(item, 'item_name', '')
                            key = norm(item_name)
                            
                            if key in our_norm:
                                matched_name = our_norm[key]
                                
                                if st.session_state.get('price_field_sidebar') == "Минимальная":
                                    price = item.min_price
                                elif st.session_state.get('price_field_sidebar') == "Средняя":
                                    price = item.average_price
                                else:
                                    price = item.max_price
                                
                                history_records.append({
                                    "Дата": now_str,
                                    "Предмет": matched_name,
                                    "Мин_цена": item.min_price,
                                    "Средняя_цена": item.average_price,
                                    "Макс_цена": item.max_price,
                                    "Лотов_сейчас": item.total_count
                                })
                                
                                if price > 1 and getattr(item, 'total_count', 0) > 0:
                                    st.session_state['df'].loc[matched_name, "Маркет"] = price
                                    updated_count += 1
                        
                        if history_records:
                            hist_df = pd.DataFrame(history_records)
                            if os.path.exists(HISTORY_FILE):
                                hist_df.to_csv(HISTORY_FILE, mode='a', header=False, index=False)
                            else:
                                hist_df.to_csv(HISTORY_FILE, index=False)
                        
                        return updated_count, None
                    
                    updated, error = asyncio.run(fetch_and_save_history())
                    
                    if error:
                        st.error(error)
                    elif updated > 0:
                        save_data()
                        st.success(f"✅ Обновлено {updated} предметов. Данные добавлены в историю.")
                        st.rerun()
                    else:
                        st.warning("Не удалось обновить цены (возможно, нет лотов или совпадений).")
                        
                except Exception as e:
                    st.error(f"Ошибка при запросе: {e}")

    # --- КНОПКА БЭКАПА ---
    st.markdown("---")
    st.markdown("### 💾 Резервная копия")
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "rb") as f:
            st.download_button(
                label="📥 Скачать базу (CSV)",
                data=f,
                file_name="data_backup.csv",
                mime="text/csv",
                help="Сохраните этот файл, если сайт 'умрет', вы сможете загрузить его обратно."
            )

# ==========================================
# ВКЛАДКИ
# ==========================================
tab_input, tab_analysis, tab_cart, tab_charts, tab_restore, tab_api_test = st.tabs([
    "📥 Ввод данных", 
    "📈 Анализ рынка",
    "🛒 Сборка рейса",
    "🏆 Графики",
    "⚙️ База данных",
    "🧪 Тест API и История"
])

# ==========================================
# ВКЛАДКА 6: ТЕСТ API и ИСТОРИЯ
# ==========================================
with tab_api_test:
    st.header("🧪 Тест API Majestic")
    st.caption(
        "API возвращает СТАТИСТИКУ СДЕЛОК за период (мин/средняя/макс цена продаж), "
        "а НЕ текущую цену лотов на витрине."
    )

    api_key = st.text_input("API-ключ", type="password", help="Ключ выдается на id.majestic-rp.ru/api")

    server_options = [s.name for s in Server]
    selected_server_name = st.selectbox(
        "Сервер", server_options,
        index=server_options.index("MEMPHIS") if "MEMPHIS" in server_options else 0,
        help="Должен совпадать с сервером, на котором вы играете."
    )

    show_raw = st.checkbox("👀 Показать сырой список из API (для сверки названий)")

    if st.button("🚀 Запросить данные с маркета (только просмотр)", type="primary"):
        if not api_key:
            st.error("Введите API-ключ!")
        else:
            with st.spinner("Подключаемся к Majestic..."):
                try:
                    selected_server = getattr(Server, selected_server_name)

                    async def fetch_data():
                        api = MajesticApi(api_key, selected_server)
                        return await api.marketplace.items()

                    stats = asyncio.run(fetch_data())

                    st.info(
                        f"Сервер: {stats.server_name} | "
                        f"Обновлено: {stats.last_updated:%d.%m.%Y %H:%M} | "
                        f"Период: {stats.period_days} дн."
                    )

                    items = stats.items or []
                    if items:
                        st.success(f"Получено {len(items)} предметов с маркета!")

                        if show_raw:
                            raw = pd.DataFrame(
                                [
                                    {
                                        "Название в API": it.item_name,
                                        "Продано": it.sold_count,
                                        "Лотов": it.total_count,
                                        "Мин": it.min_price,
                                        "Средняя": it.average_price,
                                        "Макс": it.max_price,
                                    }
                                    for it in items
                                ]
                            )
                            st.dataframe(raw, use_container_width=True)

                        our_norm = {norm(name): name for name in st.session_state["items"]}

                        comparison_data = []
                        for item in items:
                            key = norm(getattr(item, "item_name", ""))
                            if key in our_norm:
                                matched = our_norm[key]
                                comparison_data.append(
                                    {
                                        "Название": matched,
                                        "Цена в базе": st.session_state["df"].loc[matched, "Маркет"],
                                        "Мин (сделки)": item.min_price,
                                        "Средняя (сделки)": item.average_price,
                                        "Макс (сделки)": item.max_price,
                                        "Продано за период": item.sold_count,
                                        "Лотов сейчас": item.total_count,
                                    }
                                )

                        if comparison_data:
                            st.subheader("Сравнение цен (База vs статистика API):")
                            st.dataframe(pd.DataFrame(comparison_data), use_container_width=True)
                        else:
                            st.warning("Ни один предмет не совпал с базой.")
                    else:
                        st.warning("API вернул пустой список.")
                except Exception as e:
                    st.error(f"Ошибка при запросе: {e}")

    st.divider()
    st.header("📈 История ваших замеров")
    
    if os.path.exists(HISTORY_FILE):
        hist_df = pd.read_csv(HISTORY_FILE)
        hist_df['Дата'] = pd.to_datetime(hist_df['Дата'])
        
        item_to_check = st.selectbox("Выберите предмет для просмотра динамики:", hist_df['Предмет'].unique())
        
        item_hist = hist_df[hist_df['Предмет'] == item_to_check].sort_values('Дата')
        
        fig = px.line(
            item_hist, 
            x='Дата', 
            y=['Мин_цена', 'Средняя_цена', 'Макс_цена'],
            title=f"Динамика цен на {item_to_check}",
            labels={'value': 'Цена ($)', 'variable': 'Тип цены'},
            markers=True
        )
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white"),
            xaxis=dict(gridcolor="#333"),
            yaxis=dict(gridcolor="#333"),
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("Сырые данные истории для этого предмета")
        st.dataframe(item_hist, use_container_width=True)
        
    else:
        st.info("История пока пуста. Нажмите «Обновить цены с маркета» в сайдбаре, чтобы начать собирать данные.")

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
                    save_data(); st.success(f"Загружено {count} предметов!"); st.rerun()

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
        col1.metric("Потенциальная прибыль", f"{int(total_profit)} $")
        col2.metric("Всего продаж (шт)", f"{int(total_items)}")
        if best_item is not None:
            col3.metric("Топ товар", f"{best_item.name}", f"{int(best_item['Прибыль в день'])} $")
        
        st.divider()
        display_cols = ["Где купить", "Цена закупки", "Цена продажи (Маркет)", "Вес 1 шт", "Общий спрос в день", "Реально продать в день", "Прибыль в день"]
        st.dataframe(result[display_cols].style.format(precision=1), use_container_width=True)
        
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            result[display_cols].to_excel(writer, sheet_name='Анализ', index=True)
            workbook = writer.book
            worksheet = writer.sheets['Анализ']
            money_fmt = workbook.add_format({'num_format': '$#,##0', 'bg_color': '#E6F4EA'})
            worksheet.set_column('A:G', 15, money_fmt)
        
        st.download_button(
            label="📥 Скачать отчет (Excel)",
            data=output.getvalue(),
            file_name="majestic_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    else:
        st.warning("Нет прибыльных позиций.")

# ==========================================
# ВКЛАДКА 3: КОРЗИНА И РЕЙС (С КАРТИНКАМИ)
# ==========================================
with tab_cart:
    st.header("Сборка рейса")
    
    col_shop, col_cart = st.columns([2, 1])
    
    with col_shop:
        st.subheader("🔥 Рейтинг по ВЫРУЧКЕ В ДЕНЬ")
        
        if 'result' in locals() and not result.empty:
            top_chart = result.sort_values("Прибыль в день", ascending=False).head(15).reset_index()
            top_chart.columns = ["Предмет"] + list(top_chart.columns[1:])
            
            fig = px.bar(
                top_chart,
                x="Прибыль в день",
                y="Предмет",
                orientation='h',
                text="Прибыль в день",
                color="Прибыль в день",
                color_continuous_scale="Reds"
            )
            fig.update_layout(
                height=400,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                yaxis=dict(autorange="reversed"),
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=0, b=0)
            )
            fig.update_traces(texttemplate='%{text:.0f} $', textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
            
            st.divider()
            
            st.subheader("🛍️ Витрина (Топ-10)")
            top_items = result.sort_values("Прибыль в день", ascending=False).head(10)
            
            for index, row in top_items.iterrows():
                # Получаем картинку (заглушку)
                img_url = get_item_image(index)
                
                st.markdown(f"""
                <div class="item-card">
                    <img src="{img_url}" class="item-image" alt="{index}">
                    <div class="item-content">
                        <div class="item-title">{index}</div>
                        <div class="item-info">Магазин: {row['Где купить']}</div>
                        <div class="item-info">Купить: {row['Цена закупки']}$ | Продать: {row['Цена продажи (Маркет)']}$</div>
                        <div class="item-info">Можно продать: {int(row['Реально продать в день'])} шт/день</div>
                        <div class="item-profit">+{int(row['Прибыль в день'])} $ в день</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"➕ Добавить {index}", key=f"add_{index}"):
                    if index in st.session_state['cart']:
                        st.session_state['cart'][index] += 1
                    else:
                        st.session_state['cart'][index] = 1
                    st.rerun()
                    
        else:
            st.warning("Нет данных для витрины.")

    with col_cart:
        st.markdown('<div class="cart-container">', unsafe_allow_html=True)
        st.subheader("🛒 Планировщик рейсов")
        
        if st.button("🤖 Авто-сборка (по дневному спросу)"):
            st.session_state['cart'] = {}
            remaining_budget = budget
            
            delivered = st.session_state.get('delivered_today', {})
            
            sorted_result = result.sort_values("Прибыль в день", ascending=False)
            
            for index, row in sorted_result.iterrows():
                if remaining_budget <= 0:
                    break
                    
                item_buy_price = row["Цена закупки"]
                daily_demand = int(row["Реально продать в день"])
                
                already_delivered = delivered.get(index, 0)
                available_demand = max(0, daily_demand - already_delivered)
                
                if item_buy_price <= 0 or available_demand <= 0:
                    continue
                
                max_by_budget = int(remaining_budget // item_buy_price)
                qty_to_buy = min(available_demand, max_by_budget)
                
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
            
            st.subheader(f"📦 План рейсов: {len(trips)}")
            
            trip_tabs = st.tabs([f"Рейс {i+1} ({trip['weight']:.1f} кг)" for i, trip in enumerate(trips)])
            
            total_all_cost = 0
            total_all_profit = 0
            
            for i, (tab, trip) in enumerate(zip(trip_tabs, trips)):
                with tab:
                    st.markdown(f"**Вес рейса: {trip['weight']:.1f} / {trunk_capacity} кг**")
                    
                    trip_cost = 0
                    trip_profit = 0
                    
                    for item in trip["items"]:
                        buy_price = item["buy_price"]
                        sell_price = result.loc[item["name"], "Цена продажи (Маркет)"]
                        profit = (sell_price - buy_price) * item["qty"]
                        
                        trip_cost += item["total_cost"]
                        trip_profit += profit
                        
                        st.markdown(f"**{item['name']}** — {item['qty']} шт.")
                        st.caption(f"КУПИТЬ В: {item['shop']} | Вес: {item['total_weight']:.2f} кг | Закупка: {int(item['total_cost'])} $ | Прибыль: +{int(profit)} $")
                        st.markdown("---")
                        
                    st.success(f"**Итого по рейсу:** Затраты: {int(trip_cost)} $ | Прибыль: {int(trip_profit)} $")
                    
                    if st.button(f"✅ Я отвез Рейс {i+1}", key=f"deliver_trip_{i}"):
                        for item in trip["items"]:
                            item_name = item["name"]
                            item_qty = item["qty"]
                            st.session_state['delivered_today'][item_name] = st.session_state['delivered_today'].get(item_name, 0) + item_qty
                            if item_name in st.session_state['cart']:
                                del st.session_state['cart'][item_name]
                        st.success(f"Рейс {i+1} отвезен! Товары учтены.")
                        st.rerun()
                    
                    total_all_cost += trip_cost
                    total_all_profit += trip_profit
            
            st.divider()
            st.markdown(f"### Общая сумма всех рейсов:")
            st.markdown(f"**Затраты:** {int(total_all_cost)} $")
            st.markdown(f"**Прибыль:** {int(total_all_profit)} $")
            
            if st.button("🗑️ Очистить все рейсы"):
                st.session_state['cart'] = {}
                st.rerun()
                
        else:
            st.info("Корзина пуста.")
        
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# ВКЛАДКА 4: ГРАФИКИ
# ==========================================
with tab_charts:
    st.header("Графики всех товаров")
    
    if 'result' in locals() and not result.empty:
        plot_data = result[result["Прибыль в день"] > 0].copy()
        
        if not plot_data.empty:
            numeric_cols = ["Прибыль с 1 шт", "Реально продать в день", "Прибыль в день"]
            for col in numeric_cols:
                plot_data[col] = pd.to_numeric(plot_data[col], errors='coerce')
            plot_data = plot_data.dropna(subset=numeric_cols)
            
            top_data = plot_data.sort_values("Прибыль в день", ascending=False)
            top_data = top_data.reset_index().rename(columns={'index': 'Предмет'})

            st.subheader("🏆 Все прибыльные позиции (Топ-30)")
            fig_bar = px.bar(
                top_data.head(30),
                x="Прибыль в день",
                y="Предмет",
                orientation='h',
                text="Прибыль в день",
                color="Прибыль в день",
                color_continuous_scale="Reds"
            )
            fig_bar.update_layout(
                height=800,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="white"),
                yaxis=dict(autorange="reversed"),
                coloraxis_showscale=False
            )
            fig_bar.update_traces(texttemplate='%{text:.0f} $', textposition='outside')
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.warning("Нет прибыльных позиций для графика.")
    else:
        st.warning("Сначала заполните данные на вкладке 'Анализ рынка'.")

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
