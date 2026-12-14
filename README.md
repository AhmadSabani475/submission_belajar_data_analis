# Proyek Analisis Data: E-Commerce Public Dataset

Proyek ini merupakan hasil analisis data pada **E-Commerce Public Dataset** (Olist) beserta dashboard interaktif berbasis Streamlit.

- **Nama:** Ahmad Rizki Sabani
- **Email:** ahmadrizki11@wastukancana.ac.id
- **ID Dicoding:** ahmad_rizki_sabani5

---

## Pertanyaan Bisnis

1. Kategori produk apa saja (dari 10 kategori terlaris) yang menghasilkan total pendapatan (*revenue*) tertinggi dan memiliki rata-rata skor ulasan (*review score*) di atas 4,0 sepanjang periode Januari 2017 hingga Agustus 2018?
2. Berapa rata-rata durasi waktu pengantaran pesanan (dalam hari) dan persentase pesanan yang mengalami keterlambatan dari tanggal estimasi di 5 negara bagian (*state*) dengan jumlah transaksi tertinggi selama tahun 2017–2018?
3. Bagaimana proporsi jumlah transaksi dan rata-rata nilai belanja (*payment value*) pada setiap metode pembayaran sepanjang tahun 2017–2018?
4. **Analisis Lanjutan (RFM Analysis):** Identifikasi pelanggan terbaik berdasarkan parameter *Recency*, *Frequency*, dan *Monetary*.

---

## Struktur Direktori

```text
submission/
├── dashboard/
│   ├── dashboard.py                         # Aplikasi dashboard Streamlit
│   └── main_data.csv                        # Dataset hasil olahan untuk dashboard
├── E-Commerce Public Dataset/               # Dataset mentah (CSV)
│   ├── customers_dataset.csv
│   ├── geolocation_dataset.csv
│   ├── order_items_dataset.csv
│   ├── order_payments_dataset.csv
│   ├── order_reviews_dataset.csv
│   ├── orders_dataset.csv
│   ├── product_category_name_translation.csv
│   ├── products_dataset.csv
│   └── sellers_dataset.csv
├── main_data.csv                            # Dataset hasil olahan dari notebook
├── Proyek_Analisis_Data.ipynb               # Notebook analisis data lengkap
├── README.md
└── requirements.txt                         # Daftar dependensi Python
```

---

## Setup Environment

1. Pastikan Python sudah terpasang di sistem Anda.
2. (Opsional) Buat dan aktifkan *virtual environment*:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```
3. Install semua library yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```

---

## Menjalankan Dashboard Streamlit

Jalankan perintah berikut dari direktori root `submission/`:

```bash
streamlit run dashboard/dashboard.py
```

Dashboard akan terbuka di browser (default: `http://localhost:8501`) dengan fitur filter **Rentang Waktu Transaksi** dan **Filter State Pelanggan** pada sidebar.

---

## Menjalankan Notebook

Buka file `Proyek_Analisis_Data.ipynb` menggunakan Jupyter Notebook, JupyterLab, atau VS Code, lalu jalankan seluruh cell secara berurutan.
