# 📱 Bot Saham Gocap — Beli Sore Jual Pagi

Bot Telegram otomatis yang scan saham IDX setiap **Senin–Jumat jam 15.45 WIB**
dan kirim notifikasi saham yang memenuhi kriteria *oversold* ke semua subscriber.

---

## ✨ Fitur
| Fitur | Keterangan |
|---|---|
| Auto-scan | Tiap hari bursa jam 15.45 WIB |
| Kriteria | Harga <Rp1rb · Turun >2% · RSI <35 |
| Kekuatan sinyal | 🔥 Kuat / ⚡ Sedang / 📊 Lemah |
| Multi-user | Siapa saja bisa `/start` untuk subscribe |
| `/scan` manual | Bisa scan kapan saja dari Telegram |

---

## 🔑 LANGKAH 1 — Buat Bot Telegram

1. Buka Telegram → cari **@BotFather**
2. Kirim `/newbot`
3. Isi nama: `Saham Gocap Bot`
4. Isi username: `sahamgocapmu_bot` *(harus unik, tambah angka jika perlu)*
5. **Salin token** yang diberikan, contoh:
   ```
   7123456789:AAFxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

---

## 💻 LANGKAH 2 — Jalankan Lokal (VS Code)

```bash
# 1. Buka folder di VS Code, buka terminal (Ctrl+`)

# 2. Buat virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

# 3. Install dependensi
pip install -r requirements.txt

# 4. Set token (Windows PowerShell)
$env:BOT_TOKEN="TOKEN_KAMU_DISINI"
# Mac/Linux: export BOT_TOKEN="TOKEN_KAMU_DISINI"

# 5. Jalankan
python bot.py
```

Buka Telegram, kirim `/start` ke bot kamu.
Kirim `/scan` untuk test langsung.

---

## 🚀 DEPLOY GRATIS — Render.com *(Recommended)*

> ✅ Gratis | ✅ Tidak perlu kartu kredit | ✅ Worker tidak sleep

### Persiapan: Push ke GitHub
```bash
git init
git add .
git commit -m "init bot saham"
# Buat repo baru di github.com, lalu:
git remote add origin https://github.com/USERNAME/saham-bot.git
git push -u origin main
```

### Deploy di Render
1. Daftar di **render.com** (gratis, login via GitHub)
2. Klik **New → Background Worker**
3. Connect repo GitHub kamu
4. Isi settingan:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
5. Klik **Environment** → tambah variabel:
   - Key: `BOT_TOKEN`
   - Value: token dari BotFather
6. Klik **Create Background Worker**

Bot akan online dalam 2–3 menit dan berjalan 24/7 otomatis! 🎉

---

## 🚀 DEPLOY GRATIS — Railway.app *(Alternatif)*

1. Daftar di **railway.app** (gratis $5 credit/bulan)
2. **New Project → Deploy from GitHub**
3. Pilih repo kamu
4. **Variables → Add:** `BOT_TOKEN = token_kamu`
5. Deploy otomatis (Railway detect `Procfile`)

---

## 📂 Struktur File

```
saham-bot/
├── bot.py           ← Bot utama (handler + scheduler)
├── scanner.py       ← Logika screening saham
├── requirements.txt ← Dependensi Python
├── render.yaml      ← Konfigurasi Render.com
├── Procfile         ← Konfigurasi Railway/Heroku
└── subscribers.txt  ← Dibuat otomatis saat ada yang /start
```

---

## 📊 Contoh Output Bot

```
📊 SCAN SAHAM GOCAP — 15 Jan 2025
🕒 15:45 WIB  |  3 saham lolos screening

Kriteria: Harga <Rp1rb · Turun >2% · RSI <35
━━━━━━━━━━━━━━━━━━━━━━━

1. BUMI  🔥 KUAT
   💰 Harga : Rp 68
   📉 Change: -4.23%
   📊 RSI 14: 22.3  📦 Vol 3.2× avg
   🎯 Support Rp 62  |  Resist Rp 85

2. ELSA  ⚡ SEDANG
   💰 Harga : Rp 154
   📉 Change: -2.56%
   📊 RSI 14: 30.1
   🎯 Support Rp 140  |  Resist Rp 182
```

---

## ⚙️ Kustomisasi

**Tambah saham ke universe** — edit `SAHAM_UNIVERSE` di `scanner.py`

**Ubah jam scan** — edit di `bot.py`:
```python
scheduler.add_job(..., hour=15, minute=45, ...)
```

**Ubah kriteria RSI** — edit di `scanner.py`:
```python
if rsi is None or rsi >= 35:   # ganti 35 sesuai selera
```

---

## ⚠️ Disclaimer

Bot ini adalah alat bantu analisis teknikal sederhana.
**Bukan rekomendasi investasi.** Selalu lakukan riset sendiri (DYOR)
dan pasang stop-loss untuk manajemen risiko.
