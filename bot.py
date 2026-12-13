import os
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# Hariç tutmak istemiyorsanız boş küme yapabilirsiniz: set()
HARIC_TUTULANLAR = {"BTCUSDT.P", "ETHUSDT.P", "BNBUSDT.P"}


def telegram_gonder(mesaj: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mesaj,
        "parse_mode": "Markdown",
    }
    response = requests.post(url, json=payload, timeout=15)
    response.raise_for_status()


def tradingview_binance_futures_tara() -> None:
    url = "https://scanner.tradingview.com/crypto/scan"
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/json",
    }

    # Binance borsasındaki USDT sürekli vadeli (.P) kontratları 15dk değişime göre sırala
    payload = {
        "filter": [
            {"left": "exchange", "operation": "equal", "right": "BINANCE"},
            {"left": "name", "operation": "match", "right": "USDT.P$"},
            {"left": "change|15", "operation": "nempty"},
        ],
        "options": {"lang": "en"},
        "symbols": {"query": {"types": []}, "tickers": []},
        "columns": [
            "name",
            "close",
            "change|15",
            "volume|15",
        ],
        "sort": {"sortBy": "change|15", "sortOrder": "desc"},
        "range": [0, 30],
    }

    response = requests.post(url, json=payload, headers=headers, timeout=20)
    response.raise_for_status()
    veriler = response.json().get("data", [])

    ilk_10 = []
    for satir in veriler:
        d = satir.get("d", [])
        if len(d) < 4:
            continue
        sembol, fiyat, degisim_15dk, hacim_15dk = d[0], d[1], d[2], d[3]
        if sembol in HARIC_TUTULANLAR or degisim_15dk is None:
            continue
        ilk_10.append((sembol, fiyat, degisim_15dk, hacim_15dk))
        if len(ilk_10) == 10:
            break

    if not ilk_10:
        print("TradingView'den uygun Binance Futures verisi dönmedi.")
        return

    mesaj_satirlari = ["📈 *TradingView — Binance Futures (Son 15dk En Çok Yükselen 10)*\n"]
    for sira, (sembol, fiyat, degisim, _) in enumerate(ilk_10, start=1):
        temiz_isim = sembol.replace(".P", "")
        isaret = "+" if degisim > 0 else ""
        mesaj_satirlari.append(
            f"{sira}. *{temiz_isim}* → `{isaret}{degisim:.2f}%` (`${fiyat}`)"
        )

    mesaj = "\n".join(mesaj_satirlari)
    print(mesaj)
    telegram_gonder(mesaj)


if __name__ == "__main__":
    tradingview_binance_futures_tara()
