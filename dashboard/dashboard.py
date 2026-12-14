import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="E-Commerce Public Dataset Dashboard",
    page_icon="📊",
    layout="wide"
)

sns.set_theme(style="whitegrid")


@st.cache_data
def load_data():
    # Menangani path agar aman baik saat dijalankan lokal maupun di Streamlit Cloud
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "main_data.csv")
    if not os.path.exists(csv_path):
        csv_path = "main_data.csv"

    df = pd.read_csv(csv_path)
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"])
    return df


all_df = load_data()

# --- SIDEBAR FILTER ---
st.sidebar.header("Filter Data")

min_date = all_df["order_purchase_timestamp"].min().date()
max_date = all_df["order_purchase_timestamp"].max().date()

start_date, end_date = st.sidebar.date_input(
    label="Rentang Waktu Transaksi",
    min_value=min_date,
    max_value=max_date,
    value=[min_date, max_date]
)

state_list = sorted(all_df["customer_state"].dropna().unique().tolist())
selected_states = st.sidebar.multiselect(
    label="Filter State Pelanggan (Kosongkan untuk Semua)",
    options=state_list,
    default=[]
)

# Terapkan filter
main_df = all_df[
    (all_df["order_purchase_timestamp"].dt.date >= start_date) &
    (all_df["order_purchase_timestamp"].dt.date <= end_date)
]

if selected_states:
    main_df = main_df[main_df["customer_state"].isin(selected_states)]

# --- HEADER & KPI METRICS ---
st.title("📊 E-Commerce Public Dataset Dashboard")
st.markdown("Dashboard analisis performa produk, efisiensi logistik, metode pembayaran, dan segmentasi pelanggan (RFM).")

orders_level_df = main_df.drop_duplicates(subset=["order_id"]).copy()

col1, col2, col3, col4 = st.columns(4)
with col1:
    total_orders = orders_level_df["order_id"].nunique()
    st.metric("Total Pesanan", f"{total_orders:,}")

with col2:
    total_revenue = main_df["price"].sum()
    st.metric("Total Revenue (BRL)", f"{total_revenue:,.2f}")

with col3:
    avg_delivery = orders_level_df["delivery_time"].mean()
    st.metric("Rata-Rata Pengiriman", f"{avg_delivery:.2f} Hari" if pd.notna(avg_delivery) else "-")

with col4:
    avg_rating = orders_level_df["review_score"].mean()
    st.metric("Rata-Rata Skor Ulasan", f"{avg_rating:.2f} / 5.0" if pd.notna(avg_rating) else "-")

st.divider()

# --- PERTANYAAN 1: PERFORMA KATEGORI PRODUK ---
st.subheader("1. Performa Kategori Produk Terbaik (Skor Ulasan > 4,0)")

category_viz_df = main_df.groupby("product_category_name_english").agg(
    total_revenue=("price", "sum"),
    total_items=("order_item_id", "count"),
    avg_review=("review_score", "mean")
).reset_index()

top_10_rev = category_viz_df.sort_values(by="total_revenue", ascending=False).head(10)
qualified_categories = top_10_rev[top_10_rev["avg_review"] > 4.0].sort_values(by="total_revenue", ascending=False)

if not qualified_categories.empty:
    fig1, ax1 = plt.subplots(nrows=1, ncols=2, figsize=(16, 6))
    colors_cat = ["#1f77b4"] + ["#d3d3d3"] * (len(qualified_categories) - 1)

    sns.barplot(
        x="total_revenue", y="product_category_name_english",
        data=qualified_categories, palette=colors_cat, hue="product_category_name_english",
        legend=False, ax=ax1[0]
    )
    ax1[0].set_title("Total Revenue Kategori Terlaris (Rating > 4,0)", fontsize=12, fontweight="bold")
    ax1[0].set_xlabel("Total Revenue (BRL)")
    ax1[0].set_ylabel(None)
    ax1[0].set_xlim(0, qualified_categories["total_revenue"].max() * 1.18)
    ax1[0].bar_label(ax1[0].containers[0], fmt="%.0f", padding=4)

    sns.barplot(
        x="avg_review", y="product_category_name_english",
        data=qualified_categories, palette=colors_cat, hue="product_category_name_english",
        legend=False, ax=ax1[1]
    )
    ax1[1].set_title("Rata-Rata Skor Ulasan Pelanggan", fontsize=12, fontweight="bold")
    ax1[1].set_xlabel("Skor Ulasan (1–5)")
    ax1[1].set_ylabel(None)
    ax1[1].set_xlim(0, 5.2)
    ax1[1].bar_label(ax1[1].containers[0], fmt="%.2f", padding=4)

    plt.tight_layout()
    st.pyplot(fig1)
else:
    st.info("Tidak ada kategori dengan skor ulasan di atas 4,0 pada filter yang dipilih.")

st.divider()

# --- PERTANYAAN 2: EFISIENSI LOGISTIK ---
st.subheader("2. Efisiensi Logistik pada Top 5 State Transaksi Tertinggi")

state_viz_df = orders_level_df.groupby("customer_state").agg(
    total_orders=("order_id", "nunique"),
    avg_delivery_days=("delivery_time", "mean"),
    late_rate=("is_late", lambda x: x.mean() * 100)
).reset_index().sort_values(by="total_orders", ascending=False).head(5)

if not state_viz_df.empty:
    fig2, ax2 = plt.subplots(nrows=1, ncols=2, figsize=(15, 6))
    colors_state = ["#1f77b4"] + ["#d3d3d3"] * (len(state_viz_df) - 1)

    sns.barplot(
        x="customer_state", y="avg_delivery_days",
        data=state_viz_df, palette=colors_state, hue="customer_state",
        legend=False, ax=ax2[0]
    )
    ax2[0].set_title("Rata-Rata Durasi Pengiriman (Hari)", fontsize=12, fontweight="bold")
    ax2[0].set_xlabel("State Pelanggan")
    ax2[0].set_ylabel("Rata-Rata Hari")
    ax2[0].set_ylim(0, state_viz_df["avg_delivery_days"].max() * 1.18)
    ax2[0].bar_label(ax2[0].containers[0], fmt="%.2f", padding=3)

    sns.barplot(
        x="customer_state", y="late_rate",
        data=state_viz_df, palette=colors_state, hue="customer_state",
        legend=False, ax=ax2[1]
    )
    ax2[1].set_title("Persentase Keterlambatan Pengiriman (%)", fontsize=12, fontweight="bold")
    ax2[1].set_xlabel("State Pelanggan")
    ax2[1].set_ylabel("Persentase Terlambat (%)")
    ax2[1].set_ylim(0, max(state_viz_df["late_rate"].max() * 1.18, 1))
    ax2[1].bar_label(ax2[1].containers[0], fmt="%.2f%%", padding=3)

    plt.tight_layout()
    st.pyplot(fig2)

st.divider()

# --- PERTANYAAN 3: METODE PEMBAYARAN ---
st.subheader("3. Perilaku Penggunaan Metode Pembayaran")

payment_viz_df = orders_level_df.groupby("payment_type").agg(
    total_orders=("order_id", "nunique"),
    avg_payment=("payment_value", "mean")
).reset_index().sort_values(by="total_orders", ascending=False)

if not payment_viz_df.empty:
    payment_viz_df["order_percentage"] = (
        payment_viz_df["total_orders"] / payment_viz_df["total_orders"].sum()
    ) * 100

    fig3, ax3 = plt.subplots(nrows=1, ncols=2, figsize=(15, 6))
    colors_pay = ["#1f77b4"] + ["#d3d3d3"] * (len(payment_viz_df) - 1)

    sns.barplot(
        x="order_percentage", y="payment_type",
        data=payment_viz_df, palette=colors_pay, hue="payment_type",
        legend=False, ax=ax3[0]
    )
    ax3[0].set_title("Proporsi Transaksi per Metode Pembayaran (%)", fontsize=12, fontweight="bold")
    ax3[0].set_xlabel("Persentase Transaksi (%)")
    ax3[0].set_ylabel("Metode Pembayaran")
    ax3[0].set_xlim(0, payment_viz_df["order_percentage"].max() * 1.18)
    ax3[0].bar_label(ax3[0].containers[0], fmt="%.2f%%", padding=4)

    sns.barplot(
        x="avg_payment", y="payment_type",
        data=payment_viz_df, palette=colors_pay, hue="payment_type",
        legend=False, ax=ax3[1]
    )
    ax3[1].set_title("Rata-Rata Nilai Belanja (BRL)", fontsize=12, fontweight="bold")
    ax3[1].set_xlabel("Rata-Rata Nilai Transaksi (BRL)")
    ax3[1].set_ylabel(None)
    ax3[1].set_xlim(0, payment_viz_df["avg_payment"].max() * 1.18)
    ax3[1].bar_label(ax3[1].containers[0], fmt="%.2f", padding=4)

    plt.tight_layout()
    st.pyplot(fig3)

st.divider()

# --- ANALISIS LANJUTAN: RFM ANALYSIS ---
st.subheader("4. Analisis Lanjutan: Best Customer Based on RFM Parameters")

if not orders_level_df.empty:
    rfm_df = orders_level_df.groupby(by="customer_unique_id", as_index=False).agg({
        "order_purchase_timestamp": "max",
        "order_id": "nunique",
        "payment_value": "sum"
    })
    rfm_df.columns = ["customer_unique_id", "max_order_timestamp", "frequency", "monetary"]

    recent_date = orders_level_df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm_df["recency"] = (recent_date - rfm_df["max_order_timestamp"]).dt.days
    rfm_df["short_id"] = rfm_df["customer_unique_id"].str[:8]

    fig4, ax4 = plt.subplots(nrows=1, ncols=3, figsize=(18, 6))
    colors_rfm = ["#1f77b4"] * 5

    top_recency = rfm_df.sort_values(by="recency", ascending=True).head(5)
    sns.barplot(
        y="recency", x="short_id", data=top_recency,
        palette=colors_rfm[:len(top_recency)], hue="short_id", legend=False, ax=ax4[0]
    )
    ax4[0].set_title("By Recency (days)", fontsize=13, fontweight="bold")
    ax4[0].set_xlabel("Customer ID (8 digit awal)")
    ax4[0].set_ylabel(None)
    ax4[0].set_ylim(0, max(top_recency["recency"].max() * 1.2, 5))
    for container in ax4[0].containers:
        ax4[0].bar_label(container, fmt="%.0f", padding=3)
    ax4[0].tick_params(axis="x", rotation=30)

    top_freq = rfm_df.sort_values(by="frequency", ascending=False).head(5)
    sns.barplot(
        y="frequency", x="short_id", data=top_freq,
        palette=colors_rfm[:len(top_freq)], hue="short_id", legend=False, ax=ax4[1]
    )
    ax4[1].set_title("By Frequency (orders)", fontsize=13, fontweight="bold")
    ax4[1].set_xlabel("Customer ID (8 digit awal)")
    ax4[1].set_ylabel(None)
    ax4[1].set_ylim(0, top_freq["frequency"].max() * 1.18)
    ax4[1].bar_label(ax4[1].containers[0], fmt="%.0f", padding=3)
    ax4[1].tick_params(axis="x", rotation=30)

    top_mon = rfm_df.sort_values(by="monetary", ascending=False).head(5)
    sns.barplot(
        y="monetary", x="short_id", data=top_mon,
        palette=colors_rfm[:len(top_mon)], hue="short_id", legend=False, ax=ax4[2]
    )
    ax4[2].set_title("By Monetary (BRL)", fontsize=13, fontweight="bold")
    ax4[2].set_xlabel("Customer ID (8 digit awal)")
    ax4[2].set_ylabel(None)
    ax4[2].set_ylim(0, top_mon["monetary"].max() * 1.18)
    ax4[2].bar_label(ax4[2].containers[0], fmt="%.0f", padding=3)
    ax4[2].tick_params(axis="x", rotation=30)

    plt.tight_layout()
    st.pyplot(fig4)

st.caption("Copyright © 2026 - Ahmad Rizki Sabani | Proyek Analisis Data Dicoding")