import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from discord.ext import commands
from database import cursor, conn

# FUNGSI UTAMA

def tambah_poin(user_id, jumlah):
    cursor.execute("SELECT poin FROM skor WHERE user_id=?", (user_id,))
    data = cursor.fetchone()

    if data:
        total = data[0] + jumlah
        cursor.execute("UPDATE skor SET poin=? WHERE user_id=?", (total, user_id))
    else:
        cursor.execute("INSERT INTO skor (user_id, poin) VALUES (?, ?)", (user_id, jumlah))


def get_poin(user_id):
    cursor.execute("SELECT poin FROM skor WHERE user_id=?", (user_id,))
    data = cursor.fetchone()
    return data[0] if data else 0


def get_leaderboard(limit=10):
    cursor.execute("""
        SELECT user_id, poin
        FROM skor
        ORDER BY poin DESC
        LIMIT ?
    """, (limit,))
    return cursor.fetchall()



# COMMAND DISCORD

class Poin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # 🔹 CEK POIN SENDIRI
    @commands.command()
    async def poin(self, ctx):
        total = get_poin(ctx.author.id)
        await ctx.send(f"🎯 {ctx.author.mention} punya {total} poin!")

    # 🔹 LEADERBOARD
    @commands.command()
    async def rank(self, ctx):
        data = get_leaderboard()

        if not data:
            await ctx.send("Belum ada data poin.")
            return

        text = "🏆 Leaderboard\n\n"

        for i, (user_id, poin) in enumerate(data, start=1):
            user = await self.bot.fetch_user(user_id)
            text += f"{i}. {user.name} - {poin} poin\n"

        await ctx.send(text)


# =========================
# 🔌 SETUP
# =========================
async def setup(bot):
    await bot.add_cog(Poin(bot))