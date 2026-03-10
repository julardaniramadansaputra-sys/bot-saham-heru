"""
scanner.py ─ Screening saham IDX
Kriteria: Harga < Rp1000 | Turun > 2% hari ini | RSI 14 < 35
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import pytz
import logging

logger = logging.getLogger(__name__)
WIB = pytz.timezone("Asia/Jakarta")

# ─────────────────────────────────────────────────────────────
#  UNIVERSE SAHAM  ─ tambah / hapus sesuai kebutuhan
#  Fokus saham liquid yang harganya sering < Rp 1.000
# ─────────────────────────────────────────────────────────────
SAHAM_UNIVERSE = [
    "BUMI.JK","ENRG.JK","MYRX.JK","BIPI.JK","BRMS.JK",
    "DEWA.JK","TKGA.JK","WINS.JK","TPPI.JK","ELSA.JK",
    "RIGS.JK","BULL.JK","BLTA.JK","NELY.JK","MBSS.JK",
    "GIAA.JK","CMPP.JK","MIRA.JK","SMDR.JK","BIRD.JK",
    "BAJA.JK","GDST.JK","ISSP.JK","NIKL.JK","PICO.JK",
    "ALKA.JK","BTON.JK","KRAS.JK","INAI.JK","MYTX.JK",
    "SRIL.JK","RICY.JK","TRIS.JK","PBRX.JK","SSTM.JK",
    "ADMG.JK","POLY.JK","ARGO.JK","HDTX.JK","TFCO.JK",
    "DOID.JK","GEMS.JK","KKGI.JK","MYOH.JK","PKPK.JK",
    "ARTI.JK","SUGI.JK","MITI.JK","RUIS.JK","APEX.JK",
    "AGII.JK","DPNS.JK","EKAD.JK","ETWA.JK","INCI.JK",
    "SKBM.JK","SKLT.JK","BTEL.JK","FREN.JK","EXCL.JK",
    "BBKP.JK","BBMD.JK","BGTG.JK","BJBR.JK","BJTM.JK",
    "BMAS.JK","BNBA.JK","BNII.JK","BVIC.JK","DNAR.JK",
    "INPC.JK","MAYA.JK","MCOR.JK","NOBU.JK","SDRA.JK",
    "AGRO.JK","BBNI.JK","BBTN.JK","BNGA.JK","PNBN.JK",
    "MEGA.JK","NAGA.JK","MNBA.JK","BPII.JK","WIKA.JK",
    "WSKT.JK","PTPP.JK","ADHI.JK","MDLN.JK","SMMT.JK",
    "BSIM.JK","PALM.JK","BWPT.JK","SIMP.JK","SGRO.JK",
    "TBLA.JK","SSMS.JK","DSNG.JK","JPFA.JK","MAIN.JK",
    "CPIN.JK","ESSA.JK","MBTO.JK","MRAT.JK","KINO.JK",
    "PYFA.JK","INAF.JK","KAEF.JK","TSPC.JK","KLBF.JK",
    "HEAL.JK","PRDA.JK","IRRA.JK","SAME.JK","SILO.JK",
    "LINK.JK","MFIN.JK","ADMF.JK","BFIN.JK","TUGU.JK",
    "LSIP.JK","WIIM.JK","RMBA.JK","JKSW.JK","TMAS.JK",
    "CMNP.JK","ANTM.JK","INCO.JK","TINS.JK","PGAS.JK",
    "JSMR.JK","ADRO.JK","ITMG.JK","PTBA.JK","SMGR.JK",
]

# ─────────────────────────────────────────────────────────────
#  FUNGSI UTAMA
# ─────────────────────────────────────────────────────────────

def hitung_rsi(close: pd.Series, period: int = 14) -> float | None:
    """RSI dengan metode EWM (lebih akurat dari SMA biasa)."""
    if len(close) < period + 1:
        return None
    delta = close.diff()
    gain  = delta.where(delta > 0, 0.0)
    loss  = -delta.where(delta < 0, 0.0)
    avg_g = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_l = loss.ewm(com=period - 1, min_periods=period).mean()
    rs    = avg_g / avg_l.replace(0, np.nan)
    rsi   = 100 - (100 / (1 + rs))
    val   = rsi.iloc[-1]
    return round(float(val), 1) if not np.isnan(val) else None


def analisis_satu(ticker: str) -> dict | None:
    """
    Analisis satu saham. Return dict jika lolos kriteria, else None.
    """
    try:
        hist = yf.Ticker(ticker).history(period="60d", interval="1d")
        if hist.empty or len(hist) < 20:
            return None

        close = hist["Close"]
        harga = float(close.iloc[-1])

        # Kriteria 1 ─ Harga < Rp 1.000
        if harga >= 1000:
            return None

        # Kriteria 2 ─ Turun > 2%
        harga_kmrn = float(close.iloc[-2])
        pct = ((harga - harga_kmrn) / harga_kmrn) * 100
        if pct > -2.0:
            return None

        # Kriteria 3 ─ RSI < 35
        rsi = hitung_rsi(close)
        if rsi is None or rsi >= 35:
            return None

        # Info tambahan
        vol_hr   = float(hist["Volume"].iloc[-1])
        avg_vol  = float(hist["Volume"].tail(20).mean())
        vol_x    = round(vol_hr / avg_vol, 1) if avg_vol > 0 else 0
        low20    = int(hist["Low"].tail(20).min())
        high20   = int(hist["High"].tail(20).max())

        return {
            "ticker":    ticker.replace(".JK", ""),
            "harga":     int(harga),
            "pct":       round(pct, 2),
            "rsi":       rsi,
            "vol_x":     vol_x,
            "low20":     low20,
            "high20":    high20,
        }

    except Exception as e:
        logger.debug(f"Skip {ticker}: {e}")
        return None


def scan_saham_murah() -> list[dict]:
    """Scan semua saham di universe, kembalikan yang lolos (sort RSI terendah)."""
    logger.info(f"Memulai scan {len(SAHAM_UNIVERSE)} saham...")
    hasil = [r for t in SAHAM_UNIVERSE if (r := analisis_satu(t))]
    hasil.sort(key=lambda x: x["rsi"])
    logger.info(f"Scan selesai — {len(hasil)} saham lolos kriteria.")
    return hasil


# ─────────────────────────────────────────────────────────────
#  FORMAT PESAN TELEGRAM
# ─────────────────────────────────────────────────────────────

def _kekuatan(s: dict) -> str:
    skor = 0
    if s["rsi"] < 25:    skor += 2
    elif s["rsi"] < 30:  skor += 1
    if s["pct"] < -4:    skor += 2
    elif s["pct"] < -3:  skor += 1
    if s["vol_x"] > 2:   skor += 1
    return "🔥 KUAT" if skor >= 4 else ("⚡ SEDANG" if skor >= 2 else "📊 LEMAH")


def format_pesan(hasil: list[dict]) -> str:
    now = datetime.now(WIB)
    tgl = now.strftime("%d %b %Y")
    jam = now.strftime("%H:%M WIB")

    if not hasil:
        return (
            f"📊 *Scan Saham Gocap — {tgl}*\n"
            f"🕒 {jam}\n\n"
            "❌ Tidak ada saham memenuhi kriteria hari ini.\n\n"
            "_Kriteria: Harga <Rp1rb | Turun >2% | RSI <35_"
        )

    baris = [
        f"📊 *SCAN SAHAM GOCAP — {tgl}*",
        f"🕒 {jam}  |  *{len(hasil)} saham* lolos screening",
        "",
        "_Kriteria: Harga <Rp1rb · Turun >2% · RSI <35_",
        "━━━━━━━━━━━━━━━━━━━━━━━",
    ]

    for i, s in enumerate(hasil[:10], 1):
        vol_txt = f"  📦 Vol {s['vol_x']}× avg" if s["vol_x"] else ""
        baris += [
            "",
            f"*{i}. {s['ticker']}*  {_kekuatan(s)}",
            f"   💰 Harga : *Rp {s['harga']:,}*",
            f"   📉 Change: *{s['pct']}%*",
            f"   📊 RSI 14: *{s['rsi']}*{vol_txt}",
            f"   🎯 Support Rp {s['low20']:,}  |  Resist Rp {s['high20']:,}",
        ]

    baris += [
        "",
        "━━━━━━━━━━━━━━━━━━━━━━━",
        "💡 _Beli dekat support, target jual +1–3% pagi esok_",
        "⚠️ _Bukan rekomendasi investasi. Selalu DYOR & set stop-loss!_",
    ]
    return "\n".join(baris)
