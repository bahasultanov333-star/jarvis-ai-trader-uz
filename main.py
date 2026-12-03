import os
import time
import logging
import requests
import yfinance as yf
import pandas as pd

from telegram import Bot
from telegram.ext import Application, CommandHandler

# ==============================
# JARVIS AI TRADER UZ
# ==============================

TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

bot = Bot(token=TOKEN)

MARKETS = {
    "GOLD": "GC=F",
    "EUR/USD": "EURUSD=X",
    "BTC/USD": "BTC-USD",
    "OIL": "CL=F"
}

TIMEFRAME = "5m"


def get_signal(symbol):

    try:
        data = yf.download(
            symbol,
            period="1d",
            interval=TIMEFRAME,
            progress=False
        )

        if data.empty or len(data) < 30:
            return "WAIT", "Недостаточно данных"

        close = data["Close"]

        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        ema_fast = close.ewm(span=9).mean()
        ema_slow = close.ewm(span=21).mean()

        last_price = float(close.iloc[-1])

        if ema_fast.iloc[-1] > ema_slow.iloc[-1]:
            signal = "BUY"
        elif ema_fast.iloc[-1] < ema_slow.iloc[-1]:
            signal = "SELL"
        else:
            signal = "WAIT"

        return signal, last_price

    except Exception as error:
        logging.error(error)
        return "WAIT", "Ошибка получения данных"


async def start(update, context):

    await update.message.reply_text(
        "🤖 JARVIS AI TRADER UZ\n\n"
        "Система анализа запущена.\n"
        "Рынки: GOLD, EUR/USD, BTC/USD, OIL\n"
        "Таймфрейм: 5 минут\n\n"
        "Команда /signals — получить сигналы."
    )


async def signals(update, context):

    message = "📊 JARVIS AI TRADER UZ\n"
    message += "━━━━━━━━━━━━━━\n"

    for market, symbol in MARKETS.items():

        signal, price = get_signal(symbol)

        message += f"\n{market}\n"
        message += f"Сигнал: {signal}\n"
        message += f"Цена: {price}\n"

    message += "\n━━━━━━━━━━━━━━"
    message += "\n⚠️ Аналитические сигналы. Не финансовая рекомендация."

    await update.message.reply_text(message)


def main():

    if not TOKEN:
        raise ValueError("Не задан BOT_TOKEN")

    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("signals", signals))

    print("JARVIS AI TRADER UZ запущен!")

    application.run_polling()


if __name__ == "__main__":
    main()
