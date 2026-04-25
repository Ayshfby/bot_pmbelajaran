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

    print(f"{bot.user} online")


    for guild in bot.guilds:

        for channel in guild.text_channels:

            if channel.name in [
               "matematika",
               "fisika",
               "kimia",
               "biologi"
            ]:

                await channel.send(
"""🤖 **CLASSBOT AKTIF**

📚 Command Guru
!materi (pastikan ada file PDF yang di-attach)
!tugas (pastikan ada deskripsi tugas dan deadline, opsional attach file)
!cek_tugas <masukkan ID tugas>
!nilai <masukkan ID tugas> <masukkan poin>
!tolak <masukkan ID tugas>
importquiz <nama channel mapel> <judul quiz> (pastikan ada file txt yang di-attach dengan format (soal|jawaban A|jawaban B|jawaban C|jawaban D|jawaban benar))
!startquiz <masukkan ID quiz>
!nextsoal (pastikan quiz aktif)
!setjadwal <hari> <jam:menit> (pastikan di channel yang ingin di-set jadwalnya)



🎓 Command general
!submit <masukkan ID tugas> (pastikan ada attachment file jawaban)
!jawab <A/B/C/D>
!poin
!leaderboard
!materi_list
!baca <masukkan ID materi>
!quizrank
!rank (untuk cek rank di channel)

Bot siap digunakan.
"""
                )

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