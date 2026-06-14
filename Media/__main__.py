import asyncio
from Media import bot
from pyrogram import idle
from Media.config import LOGGER

LOOP = asyncio.get_event_loop_policy().get_event_loop()

async def main():
    try:
        await bot.start()
        ex = await bot.get_me()
        LOGGER("INFO").info(f"{ex.first_name} | 🔥 BERHASIL DIAKTIFKAN! 🔥")
    except Exception as a:
        print(a)
    LOGGER("INFO").info(f"[🔥 BOT AKTIF! 🔥]")
    await idle()

if __name__ == "__main__":
    LOGGER("Info").info("Starting Bot....")
    LOOP.run_until_complete(main())
