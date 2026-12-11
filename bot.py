
import os
import ccxt
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# Binance yerine erişim engeli takılmayan borsa
exchange = ccxt.kraken()


def telegram_gonder(mesaj: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mesaj,
        "parse_mode": "Markdown",
    }
    requests.post(url, json=payload, timeout=15).raise_for_status()


def piyasa_tara() -> None:
    ticker = exchange.fetch_ticker("BTC/USDT")
    fiyat = ticker["last"]
    hedef = 1  # Test için düşük değer; kendi hedef fiyatınızla değiştirin

    print(f"Güncel BTC/USDT Fiyatı: {fiyat}")

    if fiyat is not None and fiyat >= hedef:
        telegram_gonder(
            f"🚨 *Hedef Fiyat Aşıldı!*\n"
            f"*Parite:* BTC/USDT\n"
            f"*Güncel Fiyat:* ${fiyat}\n"
            f"*Hedef:* ${hedef}"
        )


if __name__ == "__main__":
    piyasa_tara()
