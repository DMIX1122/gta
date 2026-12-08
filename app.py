import streamlit as st
import pandas as pd
import os
import plotly.express as px
import io
import asyncio
import urllib.parse
from mj_api import MajesticApi, Server

# ==========================================
# НАСТРОЙКА ДИЗАЙНА (CSS) - MAJESTIC 1:1 (TAILWIND STYLE)
# ==========================================
st.set_page_config(page_title="Majestic: Торговый Терминал", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* Подключаем Proxima Nova (заглушка, если нет файла, используем системный) */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --color-surface: #0b0b0b;
        --color-foreground: #ffffff;
        --color-accent: #FF0055;
        --color-panel: #111111;
        --color-card: #161616;
        --color-border: #222222;
        --color-muted: #888888;
        --font-brand: 'Inter', sans-serif;
        --spacing: 0.25rem;
        --max-width: 1678px;
    }

    /* Основной фон и шрифт */
    .stApp {
        background-color: var(--color-surface);
        color: var(--color-foreground);
        font-family: var(--font-brand);
    }

    /* Ограничение ширины контента (как max-w-[1678px]) */
    .block-container {
        max-width: var(--max-width) !important;
        padding-top: 1rem;
        padding-bottom: 1rem;
        padding-left: 1rem;
        padding-right: 1rem;
        margin: 0 auto;
    }

    /* Скрываем стандартный хедер Streamlit */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}

    /* Скроллбар как на сайте */
    ::-webkit-scrollbar {
        width: 5px;
        height: 0;
    }
    ::-webkit-scrollbar-thumb {
        background-color: #babac08c;
        border-radius: 16px;
    }
    ::-webkit-scrollbar-track {
        background: transparent;
    }

    /* Сайдбар */
    [data-testid="stSidebar"] {
        background-color: var(--color-panel);
        border-right: 1px solid var(--color-border);
    }

    /* Элементы навигации */
    .nav-item {
        display: flex;
        align-items: center;
        padding: 12px 16px;
        color: var(--color-muted);
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        text-decoration: none;
        border-left: 3px solid transparent;
        transition: 0.2s;
    }
    .nav-item:hover {
        color: var(--color-foreground);
        background-color: rgba(255,255,255,0.05);
    }
    .nav-item.active {
        color: var(--color-foreground);
        border-left-color: var(--color-accent);
        background-color: var(--color-card);
    }

    /* Карточки */
    .maj-card {
        background-color: var(--color-card);
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 16px;
        border: 1px solid transparent;
        transition: 0.2s;
    }
    .maj-card:hover {
        border-color: var(--color-border);
    }
    .maj-card-title {
        color: var(--color-muted);
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 8px;
    }
    .maj-card-value {
        color: var(--color-foreground);
        font-size: 24px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .maj-card-sub {
        color: var(--color-muted);
        font-size: 13px;
    }

    /* Кнопки */
    .stButton>button {
        background-color: var(--color-accent);
        color: #fff;
        border-radius: 6px;
        font-weight: 700;
        font-size: 13px;
        text-transform: uppercase;
        border: none;
        padding: 10px 20px;
        transition: 0.2s;
        width: 100%;
    }
    .stButton>button:hover {
        filter: brightness(1.1);
    }

    /* Поля ввода */
    .stTextArea textarea, .stNumberInput input, .stSelectbox select {
        background-color: var(--color-card) !important;
        color: var(--color-foreground) !important;
        border: 1px solid var(--color-border) !important;
        border-radius: 6px !important;
        font-family: var(--font-brand);
    }

    /* Таблицы */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--color-border);
        border-radius: 6px;
        background-color: var(--color-card);
    }

    /* Заголовки */
    h1, h2, h3 {
        color: var(--color-foreground) !important;
        font-family: var(--font-brand);
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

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
def norm(s): return str(s).lower().replace("ё", "е").replace("  ", " ").strip()

def get_item_image(item_name):
    initials = item_name[:2].upper() if len(item_name) >= 2 else item_name.upper()
    encoded = urllib.parse.quote(initials)
    return f"https://ui-avatars.com/api/?name={encoded}&background=1E232E&color=E50000&size=128&bold=true&font-size=0.45"

# --- САЙДБАР (ЛЕВОЕ МЕНЮ) ---
with st.sidebar:
    st.markdown("""
    <div style="padding: 20px 0; margin-bottom: 20px;">
        <div style="font-family: 'Inter'; font-size: 24px; font-weight: 900; color: #fff; letter-spacing: 1px;">MAJESTIC</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Навигация (эмуляция)
    page = st.radio("Навигация", ["Основное", "Анализ рынка", "Сборка рейса", "Графики", "База данных", "API"], label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("### ⚙️ Параметры")
    tc = st.number_input("Багажник (кг)", min_value=1.0, value=float(settings.get("trunk_capacity", 50.0)), step=1.0)
    ms = st.slider("Доля рынка (%)", min_value=1, max_value=100, value=int(settings.get("market_share", 20)), step=1)
    b = st.number_input("Бюджет ($)", min_value=0, value=int(settings.get("budget", 50000)), step=1000)
    if (tc != settings.get("trunk_capacity") or ms != settings.get("market_share") or b != settings.get("budget")):
        save_settings(tc, ms, b)

    st.markdown("---")
    st.markdown("### 🔄 Синхронизация")
    if 'majestic_api_key' not in st.session_state: st.session_state['majestic_api_key'] = ""
    api_key = st.text_input("API-ключ", type="password", value=st.session_state['majestic_api_key'])
    if api_key != st.session_state['majestic_api_key']: st.session_state['majestic_api_key'] = api_key
    
    pf = st.radio("Цена из API:", ["Минимальная", "Средняя", "Максимальная"], horizontal=False, label_visibility="collapsed")
    st.session_state['price_field_sidebar'] = pf

    if st.button("ОБНОВИТЬ ЦЕНЫ"):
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
# ОСНОВНОЙ КОНТЕНТ
# ==========================================

# Заголовок профиля (как на скрине)
st.markdown(f"""
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 30px; padding-bottom: 20px; border-bottom: 1px solid var(--color-border);">
    <div>
        <span style="font-size: 28px; font-weight: 700; color: #fff;">Торговый Терминал</span>
        <span style="color: var(--color-muted); font-size: 16px; margin-left: 10px;">#GTA5RP</span>
    </div>
    <div style="background-color: var(--color-accent); color: #fff; padding: 8px 16px; border-radius: 4px; font-weight: 700; font-size: 14px;">
        Бюджет: ${b:,.0f}
    </div>
</div>
""", unsafe_allow_html=True)

# Расчет данных
df = st.session_state['df']
sh_cols = [c for c in df.columns if c not in ["Маркет", "Вес 1 шт", "Спрос в день"]]
df_n = df.copy()
for c in df_n.columns: df_n[c] = pd.to_numeric(df_n[c], errors='coerce').fillna(0)

sh_df = df_n[sh_cols].replace(0, pd.NA)
min_p = sh_df.min(axis=1)
valid_rows = sh_df.dropna(how='all')
best_sh = valid_rows.idxmin(axis=1) if not valid_rows.empty else pd.Series(index=sh_df.index, dtype='object')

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

# --- ВКЛАДКА: ОСНОВНОЕ ---
if page == "Основное":
    st.markdown("### Основная информация")
    
    total_profit = res["Прибыль в день"].sum() if not res.empty else 0
    total_items = res["Реально продать"].sum() if not res.empty else 0
    best_item_name = res["Прибыль в день"].idxmax() if not res.empty else "Нет"
    best_item_profit = res.loc[best_item_name, "Прибыль в день"] if not res.empty else 0
    
    # Сетка карточек
    c1, c2, c3 = st.columns(3)
    
    with c1:
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Потенциальная прибыль (день)</div>
            <div class="maj-card-value">${total_profit:,.0f}</div>
            <div class="maj-card-sub">С учетом доли рынка {ms}%</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Объем продаж (шт)</div>
            <div class="maj-card-value">{total_items:,.0f}</div>
            <div class="maj-card-sub">Реальный спрос</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c2:
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Топ товар по прибыли</div>
            <div class="maj-card-value">{best_item_name}</div>
            <div class="maj-card-sub">${best_item_profit:,.0f} в день</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Вместимость багажника</div>
            <div class="maj-card-value">{tc} кг</div>
            <div class="maj-card-sub">Ограничение веса</div>
        </div>
        """, unsafe_allow_html=True)
        
    with c3:
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Всего предметов в базе</div>
            <div class="maj-card-value">{len(st.session_state['items'])}</div>
            <div class="maj-card-sub">Доступно для анализа</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="maj-card">
            <div class="maj-card-title">Ваш бюджет</div>
            <div class="maj-card-value">${b:,.0f}</div>
            <div class="maj-card-sub">Выделено на закупку</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Полный анализ рынка")
    if not res.empty:
        st.dataframe(res[["Где купить", "Цена закупки", "Цена продажи", "Прибыль в день"]].style.format(precision=1), use_container_width=True)
    else:
        st.info("Нет данных для анализа. Заполните базу.")

# --- ВКЛАДКА: АНАЛИЗ РЫНКА ---
elif page == "Анализ рынка":
    st.markdown("### Ввод данных")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Закупка**")
        shop = st.selectbox("Магазин", st.session_state['shops'], key="in_shop")
        txt = st.text_area("Текст 'Название, Цена'", height=150, key="in_txt")
        if st.button("Загрузить в магазин"):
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
        st.markdown("**Маркет**")
        m_txt = st.text_area("Текст 'Название, Цена'", height=150, key="in_mkt")
        if st.button("Загрузить в маркет"):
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

# --- ВКЛАДКА: СБОРКА РЕЙСА ---
elif page == "Сборка рейса":
    st.markdown("### Сборка рейса")
    c1, c2 = st.columns([2, 1])
    with c1:
        st.markdown("**Топ по выручке**")
        if 'res' in locals() and not res.empty:
            top = res.sort_values("Прибыль в день", ascending=False).head(15).reset_index()
            top = top.rename(columns={"index": "Предмет"})
            fig = px.bar(top, x="Прибыль в день", y="Предмет", orientation='h', text_auto=True, color="Прибыль в день", color_continuous_scale=["#333", "#FF0055"])
            fig.update_layout(height=350, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white", yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("**Витрина**")
            for it, row in res.sort_values("Прибыль в день", ascending=False).head(10).iterrows():
                img = get_item_image(it)
                st.markdown(f"""
                <div style="background-color: var(--color-card); border-radius: 6px; padding: 15px; margin-bottom: 10px; display: flex; align-items: center; gap: 20px;">
                    <img src="{img}" style="width: 60px; height: 60px; border-radius: 4px; background: #000;">
                    <div style="flex-grow: 1;">
                        <div style="font-weight: 800; font-size: 16px; color: #fff; text-transform: uppercase;">{it}</div>
                        <div style="font-size: 13px; color: var(--color-muted);">Магазин: {row['Где купить']}</div>
                        <div style="font-size: 13px; color: var(--color-muted);">Купить: {row['Цена закупки']}$ | Продать: {row['Цена продажи']}$</div>
                        <div style="font-size: 16px; color: #00FFAA; font-weight: bold; margin-top: 4px;">+{int(row['Прибыль в день'])} $ в день</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"ДОБАВИТЬ {it}", key=f"add_{it}"):
                    st.session_state['cart'][it] = st.session_state['cart'].get(it, 0) + 1; st.rerun()
    
    with c2:
        st.markdown("**Планировщик**")
        if st.button("АВТО-СБОРКА"):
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
            
            st.write(f"Рейсов: {len(trips)}")
            tabs = st.tabs([f"Рейс {i+1} ({t['w']:.1f} кг)" for i, t in enumerate(trips)])
            
            for i, (tab, t) in enumerate(zip(tabs, trips)):
                with tab:
                    for item in t["items"]:
                        pr = (res.loc[item["name"], "Цена продажи"] - item["bp"]) * item["qty"]
                        st.markdown(f"**{item['name']}** — {item['qty']} шт.")
                        st.caption(f"🏪 {item['shop']} | Вес: {item['tw']:.2f} кг")
                    if st.button(f"ОТВЕЗТИ РЕЙС {i+1}", key=f"d_{i}"):
                        for item in t["items"]:
                            st.session_state['delivered_today'][item["name"]] = st.session_state['delivered_today'].get(item["name"], 0) + item["qty"]
                            if item["name"] in st.session_state['cart']: del st.session_state['cart'][item["name"]]
                        st.rerun()
            if st.button("ОЧИСТИТЬ"): st.session_state['cart'] = {}; st.rerun()
        else: st.info("Пусто")

# --- ВКЛАДКА: ГРАФИКИ ---
elif page == "Графики":
    st.markdown("### Графики")
    if 'res' in locals() and not res.empty:
        top = res.sort_values("Прибыль в день", ascending=False).head(30).reset_index()
        top = top.rename(columns={"index": "Предмет"})
        fig = px.bar(top, x="Прибыль в день", y="Предмет", orientation='h', text_auto=True, color="Прибыль в день", color_continuous_scale=["#333", "#FF0055"])
        fig.update_layout(height=700, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white", yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

# --- ВКЛАДКА: БАЗА ДАННЫХ ---
elif page == "База данных":
    st.markdown("### База данных")
    edf = st.data_editor(st.session_state['df'], use_container_width=True, height=600, key="edf")
    if not edf.equals(st.session_state['df']):
        st.session_state['df'] = edf; save_data(); st.rerun()

# --- ВКЛАДКА: API ---
elif page == "API":
    st.markdown("### Тест API")
    a_k = st.text_input("Ключ", type="password", key="api_tab_key")
    srv = st.selectbox("Сервер", [s.name for s in Server])
    if st.button("ЗАПРОСИТЬ"):
        if not a_k: st.error("Введите ключ")
        else:
            with st.spinner("Запрос..."):
                try:
                    async def get_data():
                        api = MajesticApi(a_k, getattr(Server, srv))
                        return await api.marketplace.items()
                    stats = asyncio.run(get_data())
                    st.info(f"Сервер: {stats.server_name} | Период: {stats.period_days} дн.")
                    items = stats.items or []
                    if items:
                        raw = pd.DataFrame([{"Название": it.item_name, "Мин": it.min_price, "Средняя": it.average_price, "Макс": it.max_price} for it in items])
                        st.dataframe(raw, use_container_width=True)
                except Exception as e: st.error(f"Ошибка: {e}")
