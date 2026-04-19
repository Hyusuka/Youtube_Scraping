# 🎬 YT Comment Scraper

Aplikasi desktop profesional untuk mengambil semua komentar dari video YouTube dan mengekspornya ke file Excel (.xlsx).

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Fitur Utama

- 🔗 **Paste & Scrape** — Cukup paste link YouTube, klik scrape
- 📊 **Real-time Progress** — Pantau progress pengambilan komentar secara real-time
- 📋 **Preview Komentar** — Preview komentar sebelum download
- 📥 **Export Excel** — Download dalam format .xlsx yang sudah diformat profesional
- 🌙 **Dark Mode** — Tampilan modern dan nyaman di mata
- 📜 **Riwayat** — Simpan riwayat scraping sebelumnya
- ⚙️ **Settings** — Kelola API key dengan mudah
- 💾 **Kompilasi .exe** — Distribusi mudah tanpa install Python

## 📦 Library yang Digunakan

| Library | Versi | Fungsi |
|---------|-------|--------|
| `customtkinter` | ≥5.2.0 | GUI framework modern (dark mode, widget premium) |
| `google-api-python-client` | ≥2.100.0 | Akses YouTube Data API v3 untuk mengambil komentar |
| `openpyxl` | ≥3.1.2 | Membuat & menulis file Excel (.xlsx) |
| `Pillow` | ≥10.0.0 | Penanganan gambar untuk GUI |
| `pyinstaller` | ≥6.0.0 | Kompilasi Python ke .exe |

## 🚀 Cara Instalasi

### 1. Clone Repository
```bash
git clone https://github.com/Hyusuka/Youtube_Scraping.git
cd Youtube_Scraping
```

### 2. Buat Virtual Environment (Opsional tapi Direkomendasikan)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Dapatkan YouTube API Key
1. Buka [Google Cloud Console](https://console.cloud.google.com/)
2. Buat project baru atau pilih yang sudah ada
3. Aktifkan **YouTube Data API v3**
4. Buat **API Key** di menu Credentials
5. Salin API Key

### 5. Jalankan Aplikasi
```bash
python main.py
```

### 6. Masukkan API Key
- Buka **Settings** (⚙️) di aplikasi
- Paste API Key
- Klik **Test API Key** untuk memverifikasi
- Klik **Save API Key**

## 📖 Cara Penggunaan

1. **Salin link YouTube** dari browser
2. **Paste link** ke input field di aplikasi (atau klik tombol Paste)
3. **Klik "Scrape Comments"** dan tunggu proses selesai
4. **Preview komentar** di tabel
5. **Klik "Download Excel"** untuk menyimpan ke file .xlsx

## 🔨 Build .exe

Untuk membuat file .exe yang bisa didistribusikan:

```bash
# Jalankan build script
build.bat
```

Atau secara manual:
```bash
pyinstaller --noconfirm --onefile --windowed --name "YTCommentScraper" --collect-all customtkinter --collect-all google_api_python_client main.py
```

File .exe akan tersedia di folder `dist/`.

## 📊 Format Output Excel

File Excel yang dihasilkan memiliki 4 sheet:

1. **Video Info** — Metadata video (judul, channel, views, likes, dll.)
2. **Comments** — Semua komentar utama (username, teks, likes, tanggal)
3. **Replies** — Semua balasan komentar
4. **Summary** — Statistik ringkasan (top commenters, most liked, dll.)

## 📁 Struktur Project

```
Youtube_Scraping/
├── main.py                    # Entry point
├── requirements.txt           # Dependencies
├── build.bat                  # Build script .exe
├── README.md                  # Dokumentasi
├── core/
│   ├── youtube_scraper.py     # Logic scraping YouTube
│   └── excel_exporter.py      # Logic export Excel
├── gui/
│   ├── app.py                 # Main application window
│   ├── components/
│   │   ├── header.py          # Header component
│   │   ├── url_input.py       # URL input component
│   │   ├── progress_panel.py  # Progress bar component
│   │   ├── result_table.py    # Table preview component
│   │   ├── settings_dialog.py # Settings dialog
│   │   └── sidebar.py         # Sidebar navigation
│   └── themes/
│       └── colors.py          # Color & font definitions
└── utils/
    ├── config.py              # Configuration manager
    └── helpers.py             # Helper functions
```

## ⚠️ Catatan Penting

- **API Quota**: YouTube Data API memiliki quota harian 10.000 units (free tier). Setiap request `commentThreads.list` menggunakan ~1 unit.
- **Komentar Disabled**: Beberapa video menonaktifkan komentar, sehingga tidak bisa di-scrape.
- **Rate Limiting**: Aplikasi sudah mengimplementasikan delay untuk menghindari rate limiting.

## 📄 Lisensi

MIT License — Bebas digunakan untuk keperluan pribadi maupun komersial.
