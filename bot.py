Python
import os
import ccxt
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
exchange = ccxt.binance()

def telegram_gonder(mesaj: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": mesaj, "parse_mode": "Markdown"}, timeout=15).raise_for_status()

def piyasa_tara() -> None:
    ticker = exchange.fetch_ticker("BTC/USDT")
    fiyat = ticker["last"]
    hedef = 95000  # Kendi hedef fiyatınızı buraya yazın

    if fiyat is not None and fiyat >= hedef:
        telegram_gonder(f"🚨 *Hedef Aşıldı!*\n*Parite:* BTC/USDT\n*Fiyat:* ${fiyat}")

if __name__ == "__main__":
    piyasa_tara()
