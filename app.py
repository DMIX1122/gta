import streamlit as st
import pandas as pd
import os
import plotly.express as px
import io
import asyncio
import urllib.parse
from mj_api import MajesticApi, Server

# ==========================================
# НАСТРОЙКА ДИЗАЙНА (CSS) - MAJESTIC PORTAL STYLE
# ==========================================
st.set_page_config(page_title="Majestic: Торговый Терминал", layout="wide", initial_sidebar_state="expanded")

BG_URL = "https://images.unsplash.com/photo-1519501025264-65ba15a82390?q=80&w=1920&auto=format&fit=crop"

st.markdown(f"""
<style>
    /* Растягиваем контент на всю ширину */
    .block-container {{
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
        max-width: 100% !important;
        padding-left: 2rem;
        padding-right: 2rem;
    }}
    
    /* Фон */
    .stApp {{
        background: linear-gradient(rgba(0, 0, 0, 0.85), rgba(0, 0, 0, 0.95)), url("{BG_URL}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #E0E0E0;
    }}
    
    /* Заголовки */
    h1, h2, h3 {{
        color: #FFFFFF !important;
        font-family: 'Arial Black', Impact, sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 0 0 10px rgba(255, 255, 255, 0.1);
    }}
    
    /* Вкладки */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background-color: rgba(15, 15, 15, 0.9);
        padding: 8px;
        border-radius: 8px;
        border: 1px solid #222;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 45px;
        background-color: transparent;
        color: #888;
        font-weight: 800;
        font-size: 14px;
        text-transform: uppercase;
        padding: 0 20px;
        border-radius: 4px;
    }}
    .stTabs [aria-selected="true"] {{
        color: #FFFFFF;
        background-color: #E50000;
        box-shadow: 0 0 10px rgba(229, 0, 0, 0.4);
    }}
    
    /* Метрики */
    [data-testid="stMetric"] {{
        background: rgba(20, 20, 20, 0.9);
        border-radius: 8px;
        padding: 15px;
        border: 1px solid #222;
        border-left: 3px solid #E50000;
    }}
    [data-testid="stMetricValue"] {{
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 900;
    }}
    [data-testid="stMetricLabel"] {{
        color: #E50000;
        font-size: 11px;
        text-transform: uppercase;
        font-weight: bold;
    }}
    
    /* Кнопки */
    .stButton>button {{
        background: #E50000;
        color: #FFFFFF;
        border-radius: 4px;
        font-weight: bold;
        text-transform: uppercase;
        border: none;
        transition: 0.2s;
        width: 100%;
    }}
    .stButton>button:hover {{
        background: #FF1A1A;
        box-shadow: 0 0 15px rgba(229, 0, 0, 0.6);
    }}
    
    /* Поля ввода */
    .stTextArea textarea, .stNumberInput input, .stSelectbox select {{
        background-color: rgba(20, 20, 20, 0.9) !important;
        color: #FFFFFF !important;
        border: 1px solid #333 !important;
        border-radius: 4px !important;
    }}
    
    /* Сайдбар */
    [data-testid="stSidebar"] {{
        background-color: #0A0A0A;
        border-right: 1px solid #222;
    }}
    
    /* Карточки витрины */
    .item-card {{
        background-color: #141414;
        border: 1px solid #222;
        border-radius: 8px;
        padding: 15px;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 20px;
        transition: 0.2s;
    }}
    .item-card:hover {{
        border-color: #E50000;
        background-color: #1A1A1A;
    }}
    .item-image {{
        width: 70px;
        height: 70px;
        object-fit: contain;
        border-radius: 4px;
        background: #000;
        border: 1px solid #333;
    }}
    .item-content {{
        flex-grow: 1;
    }}
    .item-title {{
        font-weight: 800;
        font-size: 16px;
        color: #FFF;
        text-transform: uppercase;
        margin-bottom: 4px;
    }}
    .item-info {{
        font-size: 12px;
        color: #888;
        margin-bottom: 2px;
    }}
    .item-profit {{
        font-size: 18px;
        color: #00FFAA;
        font-weight: bold;
        margin-top: 4px;
    }}
    
    /* Корзина */
    .cart-container {{
        background-color: #0A0A0A;
        border: 1px solid #E50000;
        border-radius: 8px;
        padding: 15px;
    }}
    
    /* План рейсов */
    .trip-header {{
        color: #FFF;
        font-size: 18px;
        font-weight: 900;
        text-transform: uppercase;
        margin-top: 15px;
        border-bottom: 1px solid #E50000;
        padding-bottom: 5px;
    }}
    .trip-item {{
        background-color: #141414;
        padding: 10px;
        margin-bottom: 6px;
        border-left: 2px solid #00FFAA;
    }}
    .trip-item-shop {{
        color: #E50000;
        font-weight: bold;
        font-size: 13px;
    }}
</style>
""", unsafe_allow_html=True)

st.title("🎮 Majestic: Торговый Терминал")
st.markdown("---")

# --- Файлы ---
DATA_FILE = "data.csv"
SETTINGS_FILE = "settings.csv"
HISTORY_FILE = "price_history.csv"

# --- Инициализация ---
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try: return pd.read_csv(SETTINGS_FILE).iloc[0].to_dict()
        except Exception: pass
    return {"trunk_capacity": 50.0, "market_share": 20, "budget": 50000}

def save_settings(tc, ms, b):
    pd.DataFrame([{"trunk_capacity": tc, "market_share": ms, "budget": b}]).to_csv(SETTINGS_FILE, index=False)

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
    cols = ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE, index_col=0)
            if "Вес 1 шт" not in df.columns: df["Вес 1 шт"] = 1.0
            if "Спрос в день" not in df.columns: df["Спрос в день"] = 1.0
        except Exception:
            df = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
    else:
        df = pd.DataFrame(0.0, index=st.session_state['items'], columns=cols)
        for i, w in {"Бинт медицинский": 0.02, "Пиво Ribwasser": 0.5, "Dragy": 0.38}.items():
            if i in df.index: df.loc[i, "Вес 1 шт"] = w
        for i, d in {"Бинт медицинский": 100, "Пиво Ribwasser": 50}.items():
            if i in df.index: df.loc[i, "Спрос в день"] = d
    for c in cols:
        if c not in df.columns: df[c] = 0.0 if c not in ["Вес 1 шт", "Спрос в день"] else 1.0
    return df[cols]

if 'df' not in st.session_state:
    st.session_state['df'] = load_data()
if 'cart' not in st.session_state: st.session_state['cart'] = {}
if 'delivered_today' not in st.session_state: st.session_state['delivered_today'] = {}

def save_data(): st.session_state['df'].to_csv(DATA_FILE)

def norm(s: str) -> str:
    return str(s).lower().replace("ё", "е").replace("  ", " ").strip()

# ФУНКЦИЯ КАРТИНКИ (ui-avatars)
def get_item_image(item_name):
    clean_name = str(item_name).strip()
    initials = clean_name[:2].upper() if len(clean_name) >= 2 else clean_name.upper()
    encoded_initials = urllib.parse.quote(initials)
    return f"https://ui-avatars.com/api/?name={encoded_initials}&background=1E232E&color=E50000&size=128&bold=true&font-size=0.45"

# --- САЙДБАР ---
with st.sidebar:
    st.markdown("### ⚙️ Параметры")
    tc = st.number_input("Вместимость багажника (кг)", min_value=1.0, value=float(settings.get("trunk_capacity", 50.0)), step=1.0)
    ms = st.slider("Доля рынка (%)", min_value=1, max_value=100, value=int(settings.get("market_share", 20)), step=1)
    b = st.number_input("Бюджет ($)", min_value=0, value=int(settings.get("budget", 50000)), step=1000)
    st.info("Настройки сохраняются.")
    if (tc != settings.get("trunk_capacity") or ms != settings.get("market_share") or b != settings.get("budget")):
        save_settings(tc, ms, b)

    st.markdown("---")
    st.markdown("### 🔄 Синхронизация")
    if 'majestic_api_key' not in st.session_state: st.session_state['majestic_api_key'] = ""
    api_key = st.text_input("API-ключ", type="password", value=st.session_state['majestic_api_key'])
    if api_key != st.session_state['majestic_api_key']: st.session_state['majestic_api_key'] = api_key
    
    pf = st.radio("Цена из API:", ["Минимальная", "Средняя", "Максимальная"], horizontal=True)
    st.session_state['price_field_sidebar'] = pf

    if st.button("🔄 Обновить цены", type="primary"):
        if not st.session_state['majestic_api_key']: st.error("Введите ключ!")
        else:
            with st.spinner("Запрос..."):
                try:
                    async def fetch():
                        api = MajesticApi(st.session_state['majestic_api_key'], Server.MEMPHIS)
                        stats = await api.marketplace.items()
                        items = stats.items if hasattr(stats, 'items') else []
                        if not items: return 0, "Пустой ответ"
                        now_str = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M")
                        hist, upd = [], 0
                        our_norm = {norm(n): n for n in st.session_state['items']}
                        for it in items:
                            key = norm(getattr(it, 'item_name', ''))
                            if key in our_norm:
                                mn = our_norm[key]
                                price = it.min_price if st.session_state['price_field_sidebar'] == "Минимальная" else (it.average_price if st.session_state['price_field_sidebar'] == "Средняя" else it.max_price)
                                hist.append({"Дата": now_str, "Предмет": mn, "Мин_цена": it.min_price, "Средняя_цена": it.average_price, "Макс_цена": it.max_price, "Лотов_сейчас": it.total_count})
                                if price > 1 and getattr(it, 'total_count', 0) > 0:
                                    st.session_state['df'].loc[mn, "Маркет"] = price
                                    upd += 1
                        if hist:
                            h_df = pd.DataFrame(hist)
                            if os.path.exists(HISTORY_FILE): h_df.to_csv(HISTORY_FILE, mode='a', header=False, index=False)
                            else: h_df.to_csv(HISTORY_FILE, index=False)
                        return upd, None
                    updated, err = asyncio.run(fetch())
                    if err: st.error(err)
                    elif updated > 0: save_data(); st.success(f"Обновлено {updated} шт."); st.rerun()
                    else: st.warning("Нет совпадений или лотов.")
                except Exception as e: st.error(f"Ошибка: {e}")

    st.markdown("---")
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "rb") as f:
            st.download_button("📥 Скачать базу", data=f, file_name="data_backup.csv", mime="text/csv")

# ==========================================
# ВКЛАДКИ
# ==========================================
tab_input, tab_analysis, tab_cart, tab_charts, tab_restore, tab_api = st.tabs([
    "📥 Ввод данных", "📈 Анализ рынка", "🛒 Сборка рейса", "🏆 Графики", "⚙️ База данных", "🧪 Тест API"
])

# --- 6. API ---
with tab_api:
    st.header("Тест API")
    a_k = st.text_input("Ключ", type="password", key="api_tab_key")
    srv = st.selectbox("Сервер", [s.name for s in Server], index=[s.name for s in Server].index("MEMPHIS") if "MEMPHIS" in [s.name for s in Server] else 0)
    if st.button("🚀 Запросить", key="api_fetch"):
        if not a_k: st.error("Введите ключ")
        else:
            with st.spinner("Запрос..."):
                try:
                    async def get_data():
                        api = MajesticApi(a_k, getattr(Server, srv))
                        return await api.marketplace.items()
                    stats = asyncio.run(get_data())
                    st.info(f"Сервер: {stats.server_name} | Период: {stats.period_days} дн. | Обновлено: {stats.last_updated:%d.%m.%Y %H:%M}")
                    items = stats.items or []
                    if items:
                        st.success(f"Получено {len(items)} предметов")
                        raw = pd.DataFrame([{"Название": it.item_name, "Продано": it.sold_count, "Лотов": it.total_count, "Мин": it.min_price, "Средняя": it.average_price, "Макс": it.max_price} for it in items])
                        st.dataframe(raw, use_container_width=True)
                except Exception as e: st.error(f"Ошибка: {e}")
    st.divider()
    st.subheader("История замеров")
    if os.path.exists(HISTORY_FILE):
        h_df = pd.read_csv(HISTORY_FILE)
        h_df['Дата'] = pd.to_datetime(h_df['Дата'])
        sel = st.selectbox("Предмет:", h_df['Предмет'].unique())
        sel_df = h_df[h_df['Предмет'] == sel].sort_values('Дата')
        fig = px.line(sel_df, x='Дата', y=['Мин_цена', 'Средняя_цена', 'Макс_цена'], title=f"Цены: {sel}", markers=True)
        fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig, use_container_width=True)
    else: st.info("История пуста.")

# --- 1. Ввод ---
with tab_input:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🏪 Закупка")
        shop = st.selectbox("Магазин", st.session_state['shops'], key="in_shop")
        txt = st.text_area("Текст 'Название, Цена'", height=200, key="in_txt")
        if st.button("🚀 Загрузить", key="in_btn"):
            if txt:
                cnt = 0
                for line in txt.strip().split('\n'):
                    if ',' in line:
                        p = line.rsplit(',', 1)
                        if len(p) == 2:
                            iname, pstr = p[0].strip(), p[1].strip().replace('$', '').replace(' ', '')
                            try:
                                pr = float(pstr)
                                for oi in st.session_state['items']:
                                    if oi.lower() in iname.lower() or iname.lower() in oi.lower():
                                        st.session_state['df'].loc[oi, shop] = pr
                                        cnt += 1; break
                            except: pass
                if cnt: save_data(); st.success(f"Загружено: {cnt}"); st.rerun()
    with c2:
        st.subheader("🛒 Маркет")
        m_txt = st.text_area("Текст 'Название, Цена'", height=200, key="in_mkt")
        if st.button("🚀 Загрузить", key="in_mkt_btn"):
            if m_txt:
                cnt = 0
                for line in m_txt.strip().split('\n'):
                    if ',' in line:
                        p = line.rsplit(',', 1)
                        if len(p) == 2:
                            iname, pstr = p[0].strip(), p[1].strip().replace('$', '').replace(' ', '')
                            try:
                                pr = float(pstr)
                                for oi in st.session_state['items']:
                                    if oi.lower() in iname.lower() or iname.lower() in oi.lower():
                                        st.session_state['df'].loc[oi, "Маркет"] = pr
                                        cnt += 1; break
                            except: pass
                if cnt: save_data(); st.success(f"Загружено: {cnt}"); st.rerun()

# --- 2. Анализ ---
with tab_analysis:
    df = st.session_state['df']
    sh_cols = [c for c in df.columns if c not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
    df_n = df.copy()
    for c in df_n.columns: df_n[c] = pd.to_numeric(df_n[c], errors='coerce').fillna(0)
    
    # --- ИСПРАВЛЕНИЕ ОШИБКИ IDXMIN ---
    sh_df = df_n[sh_cols].replace(0, pd.NA)
    min_p = sh_df.min(axis=1)
    
    valid_rows = sh_df.dropna(how='all')
    if not valid_rows.empty:
        best_sh = valid_rows.idxmin(axis=1)
    else:
        best_sh = pd.Series(index=sh_df.index, dtype='object')
    # ---------------------------------
    
    res = pd.DataFrame(index=df_n.index)
    res["Вес 1 шт"] = df_n["Вес 1 шт"]; res["Спрос в день"] = df_n["Спрос в день"]
    res["Где купить"] = best_sh; res["Цена закупки"] = min_p
    res["Цена продажи"] = df_n["Маркет"]
    res["Прибыль с 1 шт"] = res["Цена продажи"] - res["Цена закупки"]
    res["Влезет в багажник"] = (tc / res["Вес 1 шт"].replace(0, 1)).apply(lambda x: int(x) if pd.notnull(x) and x != float('inf') else 0)
    res["Ваш объем продаж"] = (res["Спрос в день"] * (ms / 100)).apply(lambda x: int(x) if pd.notnull(x) else 0)
    res["Реально продать"] = res[["Влезет в багажник", "Ваш объем продаж"]].min(axis=1)
    res["Прибыль в день"] = res["Прибыль с 1 шт"] * res["Реально продать"]
    
    res = res.dropna(subset=["Цена закупки", "Цена продажи"])
    res = res[(res["Прибыль с 1 шт"] > 0) & (res["Прибыль в день"] > 0)]
    
    if not res.empty:
        tp = res["Прибыль в день"].sum()
        ti = res["Реально продать"].sum()
        bi = res.loc[res["Прибыль в день"].idxmax()]
        c1, c2, c3 = st.columns(3)
        c1.metric("Прибыль", f"{int(tp)} $"); c2.metric("Продаж", f"{int(ti)}"); c3.metric("Топ", f"{bi.name}", f"{int(bi['Прибыль в день'])} $")
        st.divider()
        st.dataframe(res.style.format(precision=1), use_container_width=True)
    else: st.warning("Нет данных.")

# --- 3. Корзина ---
with tab_cart:
    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("🔥 Топ по выручке")
        if 'res' in locals() and not res.empty:
            top = res.sort_values("Прибыль в день", ascending=False).head(15).reset_index()
            fig = px.bar(top, x="Прибыль в день", y="Предмет", orientation='h', text="Прибыль в день", color="Прибыль в день", color_continuous_scale="Reds")
            fig.update_layout(height=350, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white", yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            
            st.subheader("🛍️ Витрина")
            for it, row in res.sort_values("Прибыль в день", ascending=False).head(10).iterrows():
                img = get_item_image(it)
                st.markdown(f"""
                <div class="item-card">
                    <img src="{img}" class="item-image" alt="{it}">
                    <div class="item-content">
                        <div class="item-title">{it}</div>
                        <div class="item-info">Магазин: {row['Где купить']}</div>
                        <div class="item-info">Купить: {row['Цена закупки']}$ | Продать: {row['Цена продажи']}$</div>
                        <div class="item-profit">+{int(row['Прибыль в день'])} $ в день</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"➕ {it}", key=f"add_{it}"):
                    st.session_state['cart'][it] = st.session_state['cart'].get(it, 0) + 1; st.rerun()
    
    with c2:
        st.markdown('<div class="cart-container">', unsafe_allow_html=True)
        st.subheader("🛒 План рейсов")
        if st.button("🤖 Авто-сборка"):
            st.session_state['cart'] = {}
            rem_b = b; deliv = st.session_state.get('delivered_today', {})
            for it, row in res.sort_values("Прибыль в день", ascending=False).iterrows():
                if rem_b <= 0: break
                bp = row["Цена закупки"]; dd = int(row["Реально продать"])
                av_d = max(0, dd - deliv.get(it, 0))
                if bp <= 0 or av_d <= 0: continue
                qty = min(av_d, int(rem_b // bp))
                if qty > 0: st.session_state['cart'][it] = qty; rem_b -= qty * bp
            st.rerun()
        
        if st.session_state['cart']:
            items = []
            for it, qty in st.session_state['cart'].items():
                if it in res.index:
                    items.append({"name": it, "qty": qty, "w": res.loc[it, "Вес 1 шт"], "bp": res.loc[it, "Цена закупки"], "tw": res.loc[it, "Вес 1 шт"] * qty, "tc": res.loc[it, "Цена закупки"] * qty, "shop": res.loc[it, "Где купить"]})
            items.sort(key=lambda x: x["tw"], reverse=True)
            
            trips = []; cur_t = []; cur_w = 0
            for i in items:
                if i["w"] > tc: trips.append({"items": [i], "w": i["tw"]}); continue
                if cur_w + i["tw"] <= tc: cur_t.append(i); cur_w += i["tw"]
                else:
                    if cur_t: trips.append({"items": cur_t, "w": cur_w})
                    cur_t = [i]; cur_w = i["tw"]
            if cur_t: trips.append({"items": cur_t, "w": cur_w})
            
            st.write(f"**Всего рейсов: {len(trips)}**")
            tabs = st.tabs([f"Рейс {i+1} ({t['w']:.1f} кг)" for i, t in enumerate(trips)])
            
            tcost = 0; tprof = 0
            for i, (tab, t) in enumerate(zip(tabs, trips)):
                with tab:
                    c = 0; p = 0
                    for item in t["items"]:
                        pr = (res.loc[item["name"], "Цена продажи"] - item["bp"]) * item["qty"]
                        c += item["tc"]; p += pr
                        st.markdown(f"**{item['name']}** — {item['qty']} шт.")
                        st.caption(f"🏪 {item['shop']} | Вес: {item['tw']:.2f} кг | Закупка: {int(item['tc'])}$ | Прибыль: +{int(pr)}$")
                    st.success(f"Затраты: {int(c)}$ | Прибыль: {int(p)}$")
                    if st.button(f"✅ Отвезти Рейс {i+1}", key=f"d_{i}"):
                        for item in t["items"]:
                            st.session_state['delivered_today'][item["name"]] = st.session_state['delivered_today'].get(item["name"], 0) + item["qty"]
                            if item["name"] in st.session_state['cart']: del st.session_state['cart'][item["name"]]
                        st.rerun()
                    tcost += c; tprof += p
            st.divider()
            st.markdown(f"**Итого:** Затраты {int(tcost)}$ | Прибыль {int(tprof)}$")
            if st.button("🗑️ Очистить"): st.session_state['cart'] = {}; st.rerun()
        else: st.info("Пусто")
        st.markdown('</div>', unsafe_allow_html=True)

# --- 4. Графики ---
with tab_charts:
    if 'res' in locals() and not res.empty:
        top = res.sort_values("Прибыль в день", ascending=False).head(30).reset_index()
        fig = px.bar(top, x="Прибыль в день", y="Предмет", orientation='h', text="Прибыль в день", color="Прибыль в день", color_continuous_scale="Reds")
        fig.update_layout(height=700, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white", yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

# --- 5. База ---
with tab_restore:
    st.subheader("Ручная корректировка")
    edf = st.data_editor(st.session_state['df'], use_container_width=True, height=400, key="edf")
    if not edf.equals(st.session_state['df']):
        st.session_state['df'] = edf; save_data(); st.rerun()
    up = st.file_uploader("Загрузить CSV", type="csv")
    if up:
        try:
            nd = pd.read_csv(up, index_col=0)
            for c in ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]:
                if c not in nd.columns: nd[c] = 1.0 if c in ["Вес 1 шт", "Спрос в день"] else 0.0
            st.session_state['df'] = nd[[c for c in nd.columns if c in ["Вес 1 шт", "Спрос в день"] + st.session_state['shops'] + ["Маркет"]]]
            save_data(); st.success("Загружено"); st.rerun()
        except Exception as e: st.error(e)
