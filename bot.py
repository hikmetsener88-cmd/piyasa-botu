import os
import time
import ccxt
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

exchange = ccxt.kraken({
    "enableRateLimit": True,
})


def telegram_gonder(mesaj: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mesaj,
        "parse_mode": "Markdown",
    }
    requests.post(url, json=payload, timeout=15).raise_for_status()


def hisse_sembollerini_bul() -> list[str]:
    markets = exchange.load_markets()
    semboller = []

    for symbol, market in markets.items():
        if not market.get("active", True):
            continue
        base = (market.get("base") or "").upper()
        quote = (market.get("quote") or "").upper()
        # Kraken tokenleştirilmiş hisseleri (xStocks) genellikle 'X' ile biter
        if base.endswith("X") and len(base) >= 3 and quote in {"USD", "USDT"}:
            semboller.append(symbol)

    return semboller


def son_15dk_degisim_yuzdesi(symbol: str) -> float | None:
    # Son 2 adet 15 dakikalık mumu alır: [-2] önceki kapanış, [-1] son mum
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe="15m", limit=2)
    if not ohlcv or len(ohlcv) < 2:
        return None

    onceki_kapanis = ohlcv[-2][4]
    son_fiyat = ohlcv[-1][4]

    if not onceki_kapanis or onceki_kapanis == 0 or son_fiyat is None:
        return None

    return ((son_fiyat - onceki_kapanis) / onceki_kapanis) * 100.0


def en_cok_yukselenleri_tara() -> None:
    semboller = hisse_sembollerini_bul()
    sonuclar = []

    for symbol in semboller:
        try:
            degisim = son_15dk_degisim_yuzdesi(symbol)
            if degisim is not None:
                sonuclar.append((symbol, degisim))
            time.sleep(0.25)
        except Exception as e:
            print(f"{symbol} atlandı: {e}")

    # Yüzdelik değişime göre büyükten küçüğe sırala ve ilk 5'i al
    sonuclar.sort(key=lambda x: x[1], reverse=True)
    ilk_5 = sonuclar[:5]

    if not ilk_5:
        print("Karşılaştırılabilir hisse/xStock verisi bulunamadı.")
        return

    satirlar = ["📈 *Kraken — Son 15 Dakikada En Çok Yükselen 5 Hisse (xStocks)*\n"]
    for sira, (symbol, degisim) in enumerate(ilk_5, start=1):
        isaret = "+" if degisim > 0 else ""
        satirlar.append(f"{sira}. *{symbol}* → `{isaret}{degisim:.2f}%`")

    mesaj = "\n".join(satirlar)
    print(mesaj)
    telegram_gonder(mesaj)


if __name__ == "__main__":
    en_cok_yukselenleri_tara()
