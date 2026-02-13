import asyncio
import json
import websockets
from telegram import Bot

TELEGRAM_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

WS_URL = "wss://bankr.poptyedev.com"

bot = Bot(token=TELEGRAM_TOKEN)

# Store temporary token data
tokens_data = {}

async def listen():
    async with websockets.connect(WS_URL) as ws:
        print("Connected to Bankr WebSocket")

        while True:
            message = await ws.recv()
            data = json.loads(message)

            # NEW TOKEN
            if data["type"] == "new_token":
                token = data["token"]
                address = token["address"]

                tokens_data[address] = {
                    "name": token["name"],
                    "symbol": token["symbol"],
                    "address": address,
                    "tweetUrl": token.get("tweetUrl"),
                }

            # PRICE UPDATE
            elif data["type"] == "prices":
                for update in data["updates"]:
                    address = update["address"]
                    if address in tokens_data:
                        tokens_data[address]["price"] = update.get("priceUsd")
                        tokens_data[address]["mcap"] = update.get("marketCapUsd")

            # X UPDATE
            elif data["type"] == "x_update":
                address = data["address"]
                if address in tokens_data:
                    tokens_data[address]["xUsername"] = data.get("xUsername")
                    tokens_data[address]["xFollowers"] = data.get("xFollowers")
                    tokens_data[address]["xVerified"] = data.get("xVerified")

                    await send_token(address)

async def send_token(address):
    token = tokens_data[address]

    verified = "✅ Verified" if token.get("xVerified") else "❌ Not Verified"

    message = f"""
🚀 *New Bankr Token*

📛 Name: {token.get("name")}
🔖 Symbol: {token.get("symbol")}

💰 Price: ${token.get("price", 0):.6f}
🏦 Market Cap: ${token.get("mcap", 0):,.2f}

📜 Contract Address:
`{token.get("address")}`

🐦 X: @{token.get("xUsername")}
👥 Followers: {token.get("xFollowers")}
{verified}
"""

    await bot.send_message(
        chat_id=CHAT_ID,
        text=message,
        parse_mode="Markdown"
    )

    # Remove after sending to avoid duplicates
    del tokens_data[address]

asyncio.run(listen())
