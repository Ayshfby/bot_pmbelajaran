
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from discord.ext import commands
import discord
from database import cursor, conn
from cogs.poin import tambah_poin

class Materi(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_role("Admin")
    async def materi(self, ctx):

        # cek ada file atau tidak
        if not ctx.message.attachments:
            await ctx.send("Harap upload file PDF!")
            return

        file = ctx.message.attachments[0]

        # cek format PDF
        if not file.filename.endswith(".pdf"):
            await ctx.send("File harus PDF!")
            return

        file_url = file.url

        # ambil mapel dari channel
        mapel = ctx.channel.name.lower()

        cursor.execute("SELECT id FROM mapel WHERE nama=?", (mapel,))
        result = cursor.fetchone()

        if not result:
            # kalau belum ada → insert
            cursor.execute("INSERT INTO mapel (nama) VALUES (?)", (mapel,))
            conn.commit()
            mapel_id = cursor.lastrowid
        else:
            mapel_id = result[0]

        poin = 10

        # simpan materi
        cursor.execute("""
            INSERT INTO materi (mapel_id, file_url, poin)
            VALUES (?, ?, ?)
        """, (mapel_id, file_url, poin))

        conn.commit()

        materi_id = cursor.lastrowid

        role = discord.utils.get(ctx.guild.roles, name="Member")

        await ctx.send(
            f"{role.mention} 📚 Materi baru!\n"
            f"ID: {materi_id}\n"
            f"Ketik: !baca {materi_id} untuk membaca & dapat poin 🎯"
        )

    @commands.command()
    async def materi_list(self, ctx):

        mapel = ctx.channel.name.lower()

        cursor.execute("""
            SELECT m.id, m.file_url 
            FROM materi m
            JOIN mapel mp ON m.mapel_id = mp.id
            WHERE mp.nama=?
        """, (mapel,))

        data = cursor.fetchall()

        if not data:
            await ctx.send("Belum ada materi.")
            return

        msg = "📚 Daftar Materi:\n\n"

        for materi_id, url in data:
            msg += f"ID: {materi_id} → {url}\n"

        await ctx.send(msg)

    @commands.command()
    async def baca(self, ctx, materi_id: int):

        # cek materi ada
        cursor.execute("""
            SELECT file_url, poin FROM materi WHERE id=?
        """, (materi_id,))
        data = cursor.fetchone()

        if not data:
            await ctx.send("Materi tidak ditemukan.")
            return

        file_url, poin = data

        # cek sudah pernah baca
        cursor.execute("""
            SELECT * FROM baca_materi 
            WHERE user_id=? AND materi_id=?
        """, (ctx.author.id, materi_id))

        if cursor.fetchone():
            await ctx.send(f"Kamu sudah membaca materi ini.\n📄 {file_url}")
            return

        # simpan baca
        cursor.execute("""
            INSERT INTO baca_materi (user_id, materi_id)
            VALUES (?, ?)
        """, (ctx.author.id, materi_id))

        # tambah poin
        tambah_poin(ctx.author.id, poin)

        conn.commit()

        await ctx.send(
            f"📄 {file_url}\n\n"
            f"✅ Kamu mendapat {poin} poin 🎉"
        )

async def setup(bot):
    await bot.add_cog(Materi(bot))