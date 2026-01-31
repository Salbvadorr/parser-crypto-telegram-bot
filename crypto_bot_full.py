# crypto_bot_full.py
import os
import aiohttp
import json
import time
import math
import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
import matplotlib.pyplot as plt
from io import BytesIO
from datetime import datetime

# ---------- CONFIG ----------
BOT_TOKEN = ""
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# ---------- POPULAR COINS & ALIASES ----------
popular_coins = [
    "bitcoin","ethereum","binancecoin","ripple","cardano","solana","dogecoin",
    "polkadot","litecoin","shiba-inu","avalanche-2","matic-network","tron",
    "dai","cosmos","monero","stellar","vechain","filecoin","tezos","uniswap",
    "theta-token","chainlink","ethereum-classic","algorand","axie-infinity",
    "decentraland","leo-token","fantom","internet-computer","hedera-hashgraph",
    "ftx-token","elrond-erd-2","near","klay-token","aave","flow","eos",
    "crypto-com-chain","zcash","iota","pancakeswap-token","bitcoin-cash",
    "stellar","tezos","ethereum","solana"
]

coin_aliases = {
    "btc":"bitcoin",
    "eth":"ethereum",
    "bnb":"binancecoin",
    "xrp":"ripple",
    "ada":"cardano",
    "sol":"solana",
    "doge":"dogecoin",
    "dot":"polkadot",
    "ltc":"litecoin",
    "shib":"shiba-inu",
    "matic":"matic-network",
    "trx":"tron",
    "dai":"dai",
    "atom":"cosmos",
    "xmr":"monero",
    "xlm":"stellar",
    "vet":"vechain",
    "fil":"filecoin",
    "xtz":"tezos",
    "uni":"uniswap",
    "theta":"theta-token",
    "link":"chainlink",
    "etc":"ethereum-classic",
    "algo":"algorand",
    "axs":"axie-infinity",
    "mana":"decentraland",
    "leo":"leo-token",
    "ftm":"fantom",
    "icp":"internet-computer",
    "hbar":"hedera-hashgraph",
    "ftt":"ftx-token",
    "egld":"elrond-erd-2",
    "near":"near",
    "klay":"klay-token",
    "aave":"aave",
    "flow":"flow",
    "eos":"eos",
    "croc":"crypto-com-chain",
    "zec":"zcash",
    "iota":"iota",
    "ton":"the-open-network",
    "cake":"pancakeswap-token",
    "bch":"bitcoin-cash"
}

# ---------- CACHE & WATCHLIST ----------
price_cache = {}
last_cache_time = {}
watchlist = {}

# ---------- LOGGING ----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("crypto_bot")

# ---------- FUNCTIONS ----------
async def get_crypto_price_usd(coin_id):
    now = time.time()
    if coin_id in price_cache and now - last_cache_time.get(coin_id, 0) < 20:
        return price_cache[coin_id]

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                "https://api.coingecko.com/api/v3/simple/price",
                params={"ids": coin_id, "vs_currencies": "usd"}
            ) as resp:
                data = await resp.json()
                if coin_id in data:
                    price_cache[coin_id] = data[coin_id]["usd"]
                    last_cache_time[coin_id] = now
                    return data[coin_id]["usd"]
                return None
    except Exception as e:
        logger.error(f"Ошибка при получении цены {coin_id}: {e}")
        return None

def plot_price_graph(prices, coin_id):
    from io import BytesIO
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from datetime import datetime

    timestamps = [p[0] for p in prices]
    values = [p[1] for p in prices]
    dates = [datetime.fromtimestamp(ts / 1000) for ts in timestamps]

    plt.figure(figsize=(12,6))
    plt.plot(dates, values, color='blue', linewidth=2)
    plt.title(f"📈 {coin_id.upper()} за выбранный период", fontsize=14)
    plt.xlabel("Дата", fontsize=12)
    plt.ylabel("Цена USD", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.5)

    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%d-%m-%Y'))
    plt.gca().xaxis.set_major_locator(mdates.AutoDateLocator())
    plt.gcf().autofmt_xdate(rotation=45, ha='right')

    buf = BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()

    return buf
# ---------- HANDLERS ----------
@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    await message.reply(
        "👋 *Добро пожаловать в бот*\n\n"
        "Я помогу тебе:\n"
        "💰 узнать цену криптовалют\n"
        "📈 построить график за период\n"
        "⏰ установить ценовые уведомления\n\n"
        "📌 Основные команды:\n"
        "• `/price btc`\n"
        "• `/chart btc 7`\n"
        "• `/alert btc 50000 above`\n"
        "• `/watchlist`\n\n"
        "ℹ️ Напиши `/help`, чтобы увидеть все команды",
        parse_mode="Markdown"
    )

# ---------- PRICE COMMAND ----------
@dp.message_handler(commands=['price'])
async def cmd_price(message: types.Message):
    args = message.text.split()

    if len(args) < 2:
        await message.reply(
            "💰 *Цена криптовалюты*\n\n"
            "Использование:\n"
            "`/price btc`\n"
            "`/price bitcoin`",
            parse_mode="Markdown"
        )
        return

    coin = args[1].lower()
    if coin in coin_aliases:
        coin = coin_aliases[coin]

    price = await get_crypto_price_usd(coin)
    if price is None:
        await message.reply(
            "❌ *Монета не найдена*\n\n"
            "Проверь название.",
            parse_mode="Markdown"
        )
        return

    await message.reply(
        f"💰 *{coin.upper()}*\n\n"
        f"Текущая цена: `{price} USD`",
        parse_mode="Markdown"
    )

# ---------- CONVERT COMMAND ----------
@dp.message_handler(commands=['convert'])
async def convert_command(message: types.Message):
    args = message.text.split()
    
    if len(args) < 4:
        await message.reply(
            "⚠️ *Ошибка формата*\n\n"
            "Пример использования:\n"
            "`/convert 1 btc eth`",
            parse_mode="Markdown"
        )
        return

    try:
        amount = float(args[1])
    except ValueError:
        await message.reply("❌ *Неверное количество*")
        return

    from_coin = args[2].strip().lower()
    to_coin = args[3].strip().lower()

    if from_coin in coin_aliases:
        from_coin = coin_aliases[from_coin]
    if to_coin in coin_aliases:
        to_coin = coin_aliases[to_coin]

    from_price = await get_crypto_price_usd(from_coin)
    to_price = await get_crypto_price_usd(to_coin)

    if from_price is None or to_price is None:
        await message.reply("❌ *Одна из криптовалют не найдена*")
        return

    converted = amount * from_price / to_price

    await message.reply(
        f"💱 *Конвертер*\n\n"
        f"`{amount} {from_coin.upper()}` = `{converted:.6f} {to_coin.upper()}`",
        parse_mode="Markdown"
    )

# ---------- ALERT COMMAND ----------
@dp.message_handler(commands=['alert'])
async def alert_command(message: types.Message):
    args = message.text.split()

    if len(args) < 4:
        await message.reply(
            "⏰ *Установка уведомления*\n\n"
            "Использование:\n"
            "`/alert btc 50000 above`\n"
            "`/alert eth 3000 below`",
            parse_mode="Markdown"
        )
        return

    coin = args[1].lower()
    if coin in coin_aliases:
        coin = coin_aliases[coin]

    try:
        target_price = float(args[2])
    except ValueError:
        await message.reply("❌ Цена должна быть числом")
        return

    alert_type = args[3].lower()
    if alert_type not in ("above", "below"):
        await message.reply("❌ Тип должен быть above или `below`")
        return

    user_id = message.from_user.id
    watchlist.setdefault(user_id, []).append({
        "coin": coin,
        "price": target_price,
        "type": alert_type
    })

    await message.reply(
        "✅ *Уведомление добавлено*\n\n"
        f"Монета: `{coin.upper()}`\n"
        f"Цена: `{target_price} USD`\n"
        f"Условие: `{alert_type}`",
        parse_mode="Markdown"
    )
# ---------- WATCHLIST COMMAND ----------
@dp.message_handler(commands=['watchlist'])
async def watchlist_command(message: types.Message):
    user_id = message.from_user.id

    if user_id not in watchlist or not watchlist[user_id]:
        await message.reply(
            "📭 *Список уведомлений пуст*\n\n"
            "Ты ещё не добавил ни одного уведомления.",
            parse_mode="Markdown"
        )
        return

    text = "📋 *Твои уведомления:*\n\n"
    for i, alert in enumerate(watchlist[user_id], 1):
        text += (
            f"{i}. {alert['coin'].upper()} — "
            f"`{alert['type']}` `{alert['price']} USD`\n"
        )

    await message.reply(text, parse_mode="Markdown")

@dp.message_handler(commands=['delalert'])
async def del_alert(message: types.Message):
    user_id = message.from_user.id

    if user_id not in watchlist or not watchlist[user_id]:
        await message.reply("📭 У тебя нет уведомлений")
        return

    args = message.text.split()
    if len(args) < 2:
        await message.reply(
            "🗑 *Удаление уведомления*\n\n"
            "Используй:\n"
            "`/delalert 1`",
            parse_mode="Markdown"
        )
        return

    try:
        index = int(args[1]) - 1
        removed = watchlist[user_id].pop(index)
        await message.reply(
            f"🗑 *Уведомление удалено*\n\n"
            f"`{removed['coin'].upper()}` `{removed['price']} USD`",
            parse_mode="Markdown"
        )
    except:
        await message.reply("❌ Неверный номер")

@dp.message_handler(commands=['chart'])
async def chart_command(message: types.Message):
    args = message.text.split()
    if len(args) < 3:
        await message.reply("Пример: /chart bitcoin 7 (где 7 — количество дней)")
        return

    coin_id = args[1].lower()
    if coin_id in coin_aliases:
        coin_id = coin_aliases[coin_id]

    try:
        days = int(args[2])
    except ValueError:
        await message.reply("Количество дней должно быть числом")
        return

    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"

    # Асинхронный запрос через aiohttp
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params={"vs_currency": "usd", "days": days}) as resp:
                data = await resp.json()
    except Exception as e:
        await message.reply(f"Ошибка при получении данных: {e}")
        return

    if 'prices' not in data:
        await message.reply("⚠️ Не удалось построить график. Попробуй позже или другую монету.")
        return

    buf = plot_price_graph(data['prices'], coin_id)
    await message.reply_photo(buf)

# ---------- HELP COMMAND ----------
@dp.message_handler(commands=['help'])
async def help_command(message: types.Message):
    await message.reply(
        "📖 *Справка по боту*\n\n"
        "💰 /price <coin> — цена криптовалюты\n"
        "📈 /chart <coin> <days> — график за период\n"
        "🔄 /convert <amount> <from> <to> — конвертация\n"
        "⏰ /alert <coin> <price> <above|below> — уведомление\n"
        "🗑 /delalert <номер> — удалить уведомление\n"
        "📋 /watchlist — список уведомлений\n\n"
        "📌 Примеры:\n"
        "`/price btc`\n"
        "`/chart bitcoin 14`\n"
        "`/convert 0.5 btc usd`\n"
        "`/delalert 1`\n"
        "`/alert eth 3000 below`",
        parse_mode="Markdown"
    )

# ---------- ALERT LOOP ----------
async def alert_loop():
    while True:
        for user_id, alerts in watchlist.items():
            for alert in alerts:
                price = await get_crypto_price_usd(alert['coin'])
                if price is None:
                    continue
                if alert['type'] == 'above' and price > alert['price']:
                    await bot.send_message(user_id, f"🚨 {alert['coin'].upper()} выше {alert['price']} USD (сейчас {price})")
                elif alert['type'] == 'below' and price < alert['price']:
                    await bot.send_message(user_id, f"🚨 {alert['coin'].upper()} ниже {alert['price']} USD (сейчас {price})")
        await asyncio.sleep(60)


# ---------- START BOT ----------
if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.create_task(alert_loop())  
    print("Бот запущен. Ожидание команд...")
    executor.start_polling(dp, skip_updates=True)

