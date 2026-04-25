
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from discord.ext import commands, tasks
import datetime
from database import cursor
import discord


class Reminder(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.cek_jadwal.start()

    @tasks.loop(minutes=1)
    async def cek_jadwal(self):
        now = datetime.datetime.now()

        hari = now.strftime("%A")   # contoh: Monday
        jam = now.strftime("%H:%M") # contoh: 14:30

        cursor.execute("""
            SELECT mapel, channel_id FROM jadwal
            WHERE hari=? AND jam=?
        """, (hari, jam))

        data = cursor.fetchall()

        for mapel, channel_id in data:
            channel = self.bot.get_channel(channel_id)

            if channel:
                role = discord.utils.get(channel.guild.roles, name="Member")
                await channel.send(f"{role.mention} 📚 {mapel} dimulai!")

    @commands.command()
    @commands.has_role("Admin")
    async def setjadwal(self, ctx, hari, jam):

        mapel = ctx.channel.name
        channel_id = ctx.channel.id

        cursor.execute("""
            INSERT INTO jadwal (mapel, hari, jam, channel_id)
            VALUES (?, ?, ?, ?)
        """, (mapel, hari, jam, channel_id))

        from database import conn
        conn.commit()

        await ctx.send(f"Jadwal {mapel} ditambahkan: {hari} {jam}")
    

async def setup(bot):
    await bot.add_cog(Reminder(bot))