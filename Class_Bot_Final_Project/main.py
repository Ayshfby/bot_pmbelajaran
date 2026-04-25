import discord
from discord.ext import commands
import asyncio
from config import TOKEN

from database import setup_database

# =========================
# 🔧 SETUP INTENTS
# =========================
intents = discord.Intents.default()
intents.message_content = True  # WAJIB biar bot bisa baca command

# =========================
# 🤖 BUAT BOT
# =========================
bot = commands.Bot(command_prefix="!", intents=intents)

# =========================
# 🚀 SAAT BOT SIAP
# =========================
@bot.event
async def on_ready():
    print(f"Bot sudah login sebagai {bot.user}")

# =========================
# 📦 LOAD SEMUA COGS
# =========================

async def load_cogs():
    try:
        await bot.load_extension("cogs.materi")
        print("materi loaded")
    except Exception as e:
        print("ERROR materi:", e)

    try:
        await bot.load_extension("cogs.quiz")
        print("quiz loaded")
    except Exception as e:
        print("ERROR quiz:", e)

    try:
        await bot.load_extension("cogs.tugas")
        print("tugas loaded")
    except Exception as e:
        print("ERROR tugas:", e)

    try:
        await bot.load_extension("cogs.poin")
        print("poin loaded")
    except Exception as e:
        print("ERROR poin:", e)

    try:
        await bot.load_extension("cogs.reminder")
        print("reminder loaded")
    except Exception as e:
        print("ERROR reminder:", e)

# =========================
# 🔥 MAIN FUNCTION
# =========================
async def main():
    print("STARTING BOT...")  

    setup_database()

    async with bot:
        print("LOADING COGS...")  
        await load_cogs()

        print("CONNECTING TO DISCORD...")  
        await bot.start(TOKEN)  


# =========================
# ▶️ JALANKAN BOT
# =========================
asyncio.run(main())