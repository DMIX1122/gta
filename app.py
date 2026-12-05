import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="GTA 5 RP: Маржа", layout="wide")
st.title("📊 Маржа: Бизнесы → Маркет (Мемфис)")

# --- Файлы ---
ITEMS_FILE = "items.csv"
POINTS_FILE = "points.csv"
PRICES_FILE = "prices.csv"

def load_csv(path, columns):
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame(columns=columns)

items_df = load_csv(ITEMS_FILE, ["Предмет"])
points_df = load_csv(POINTS_FILE, ["Точка", "Тип"])
prices_df = load_csv(PRICES_FILE, ["Предмет", "Точка", "Цена"])

# Стартовые данные
if items_df.empty:
    items_df = pd.DataFrame({"Предмет": ["Пиво", "Бинт", "Леика", "Сигареты", "Вода", "Семена пшеницы"]})
    items_df.to_csv(ITEMS_FILE, index=False)

if points_df.empty:
    points_df = pd.DataFrame({
        "Точка": ["24/7 №1", "24/7 №2", "Заправка №1", "Амунка №1", "Маркет"],
        "Тип": ["Бизнес", "Бизнес", "Бизнес", "Бизнес", "Маркет"]
    })
    points_df.to_csv(POINTS_FILE, index=False)

# --- Вкладки ---
tab1, tab2, tab3, tab4 = st.tabs([
    "⚡ Быстрый ввод по точке",
    "📈 Анализ маржи",
    "🗂️ Справочники",
    "📋 Все цены"
])

# ============================================================
# ВКЛАДКА 1: БЫСТРЫЙ ВВОД
# ============================================================
with tab1:
    st.header("⚡ Быстрый ввод цен по точке")
    st.write("Выберите точку, введите цены для всех предметов и сохраните одной кнопкой.")

    if points_df.empty or items_df.empty:
        st.warning("Сначала добавьте предметы и точки на вкладке «Справочники».")
    else:
        col1, col2 = st.columns([2, 3])
        with col1:
            point = st.selectbox("Выберите точку", points_df["Точка"].tolist())
            point_type = points_df.loc[points_df["Точка"] == point, "Тип"].values[0]
            st.info(f"Тип точки: **{point_type}**")

        with col2:
            st.write("Введите цены (0 = нет данных):")
            current = prices_df[prices_df["Точка"] == point].set_index("Предмет")["Цена"].to_dict()

            input_data = {}
            for item in items_df["Предмет"].tolist():
                default = float(current.get(item, 0))
                input_data[item] = st.number_input(
                    f"{item}", min_value=0.0, step=1.0, value=default, key=f"{point}_{item}"
                )

        if st.button("💾 Сохранить все цены для этой точки", type="primary"):
            new_rows = []
            for item, price in input_data.items():
                if price > 0:
                    new_rows.append({"Предмет": item, "Точка": point, "Цена": price})
            if new_rows:
                prices_df = prices_df[prices_df["Точка"] != point]
                prices_df = pd.concat([prices_df, pd.DataFrame(new_rows)], ignore_index=True)
                prices_df.to_csv(PRICES_FILE, index=False)
                st.success(f"Сохранено {len(new_rows)} цен для «{point}».")
                st.rerun()
            else:
                st.warning("Не введено ни одной цены.")

    st.divider()
    st.subheader("📤 Загрузить CSV с ценами")
    st.write("Формат: `Предмет, Точка, Цена`")
    uploaded = st.file_uploader("CSV файл", type="csv", key="csv_upload")
    if uploaded:
        new_data = pd.read_csv(uploaded)
        if all(c in new_data.columns for c in ["Предмет", "Точка", "Цена"]):
            prices_df = pd.concat([prices_df, new_data], ignore_index=True)
            prices_df.drop_duplicates(subset=["Предмет", "Точка"], keep="last", inplace=True)
            prices_df.to_csv(PRICES_FILE, index=False)
            st.success("Данные загружены.")
            st.rerun()
        else:
            st.error("Нужны колонки: Предмет, Точка, Цена")

# ============================================================
# ВКЛАДКА 2: АНАЛИЗ МАРЖИ
# ============================================================
with tab2:
    st.header("📈 Где закупать и где продавать")

    if prices_df.empty:
        st.info("Нет цен. Введите их на вкладке «Быстрый ввод».")
    else:
        merged_all = prices_df.merge(points_df, on="Точка", how="left")

        biz = merged_all[merged_all["Тип"] == "Бизнес"]
        market = merged_all[merged_all["Тип"] == "Маркет"]

        if biz.empty or market.empty:
            st.warning("Нужны цены и по бизнесам, и по маркету.")
        else:
            # Мин. цена закупки
            buy_min = biz.loc[biz.groupby("Предмет")["Цена"].idxmin()][["Предмет", "Точка", "Цена"]]
            buy_min = buy_min.rename(columns={"Точка": "Где купить", "Цена": "Цена закупки"})

            # Макс. цена продажи
            sell_max = market.loc[market.groupby("Предмет")["Цена"].idxmax()][["Предмет", "Точка", "Цена"]]
            sell_max = sell_max.rename(columns={"Точка": "Где продать", "Цена": "Цена продажи"})

            result = pd.merge(buy_min, sell_max, on="Предмет", how="inner")

            if result.empty:
                st.warning("Нет предметов, которые есть и в бизнесах, и на маркете.")
            else:
                result["Прибыль"] = result["Цена продажи"] - result["Цена закупки"]
                result = result.sort_values("Прибыль", ascending=False)

                st.subheader("🏆 Топ по прибыли")
                st.dataframe(
                    result[["Предмет", "Где купить", "Цена закупки",
                            "Где продать", "Цена продажи", "Прибыль"]],
                    use_container_width=True
                )

                st.divider()
                st.subheader("📉 Все предметы")
                def color_profit(val):
                    return "color: red" if val < 0 else "color: green"
                styled = result.style.map(color_profit, subset=["Прибыль"])
                st.dataframe(styled, use_container_width=True)

                csv = result.to_csv(index=False).encode("utf-8-sig")
                st.download_button("📥 Скачать анализ в CSV", csv, "analysis.csv", "text/csv")

# ============================================================
# ВКЛАДКА 3: СПРАВОЧНИКИ
# ============================================================
with tab3:
    st.header("🗂️ Справочники предметов и точек")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Предметы")
        edited_items = st.data_editor(items_df, num_rows="dynamic", use_container_width=True, key="items_editor")
        if st.button("💾 Сохранить предметы"):
            edited_items.to_csv(ITEMS_FILE, index=False)
            st.success("Список предметов сохранён.")
            st.rerun()

    with col2:
        st.subheader("Точки")
        edited_points = st.data_editor(
            points_df, num_rows="dynamic", use_container_width=True, key="points_editor",
            column_config={
                "Тип": st.column_config.SelectboxColumn(
                    "Тип", options=["Бизнес", "Маркет"], required=True
                )
            }
        )
        if st.button("💾 Сохранить точки"):
            edited_points.to_csv(POINTS_FILE, index=False)
            st.success("Список точек сохранён.")
            st.rerun()

# ============================================================
# ВКЛАДКА 4: ВСЕ ЦЕНЫ
# ============================================================
with tab4:
    st.header("📋 Все введённые цены")
    st.write("Можно редактировать прямо в таблице (двойной клик) и сохранить.")
    edited_prices = st.data_editor(prices_df, num_rows="dynamic", use_container_width=True, key="prices_editor")
    if st.button("💾 Сохранить все цены"):
        edited_prices.to_csv(PRICES_FILE, index=False)
        st.success("Цены сохранены.")
        st.rerun()

    st.divider()
    st.subheader("Очистка данных")
    if st.button("🗑️ Удалить все цены (не справочники)"):
        pd.DataFrame(columns=["Предмет", "Точка", "Цена"]).to_csv(PRICES_FILE, index=False)
        st.success("Все цены удалены.")
        st.rerun()
