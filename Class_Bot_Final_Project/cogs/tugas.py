
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from discord.ext import commands
import discord
from database import cursor, conn
from cogs.poin import tambah_poin
import time

class Tugas(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @commands.has_role("Admin")
    async def tugas(self, ctx, *, arg):
        try:
            deskripsi, deadline_jam = arg.split("|")
            deadline_jam = int(deadline_jam.strip())
        except:
            await ctx.send("Format salah Gunakan: !tugas <deeskripsi> | <deadline dalam jam>")
            return
        
        deadline = int(time.time()) + (deadline_jam * 3600)

        #ambil mapel dari channel
        mapel = ctx.channel.name.lower()

        cursor.execute("SELECT id FROM mapel WHERE nama=?", (mapel,))
        result = cursor.fetchone()

        if not result:
            cursor.execute("INSERT INTO mapel (nama) VALUES (?)", (mapel,))
            conn.commit()
            mapel_id = cursor.lastrowid
        else:
            mapel_id = result[0]

        poin = 20

        cursor.execute("""
                INSERT INTO tugas (mapel_id, deskripsi, deadline, poin) VALUES (?, ?, ?, ?)
                       """, (mapel_id, deskripsi.strip(), deadline, poin))
        conn.commit()
        role = discord.utils.get(ctx.guild.roles, name="Member")
        if not role:
            role = discord.utils.get(ctx.guild.roles, name="Member")
    
        tugas_id = cursor.lastrowid
        
        # Cek apakah role ada
        if role:
            mention = role.mention
        else:
            mention = "@Member"  # Fallback jika role tidak ditemukan
        
        await ctx.send(
            f"{mention} 📢 Tugas baru!\n"
            f"ID: {tugas_id}\n"
            f"{deskripsi.strip()}\n"
            f"⏰ Deadline: {deadline_jam} jam\n"
            f"Ketik: !submit {tugas_id}",
            allowed_mentions=discord.AllowedMentions(roles=True)
        )

    @commands.command()
    async def submit(self, ctx, tugas_id: int):

        if not ctx.message.attachments:
            await ctx.send("Upload file jawaban!")
            return

        file = ctx.message.attachments[0]
        file_url = file.url

        cursor.execute("""
            SELECT deadline FROM tugas WHERE id=?
        """, (tugas_id,))
        data = cursor.fetchone()

        if not data:
            await ctx.send("Tugas tidak ditemukan.")
            return

        deadline = data[0]

        import time
        if int(time.time()) > deadline:
            await ctx.send("❌ Deadline sudah lewat!")
            return

        # simpan tanpa poin
        cursor.execute("""
            INSERT INTO submit_tugas (user_id, tugas_id, file_url)
            VALUES (?, ?, ?)
        """, (ctx.author.id, tugas_id, file_url))

        conn.commit()

        await ctx.send("✅ Tugas berhasil dikumpulkan! Menunggu penilaian guru.")

    @commands.command()
    @commands.has_role("Admin")
    async def cek_tugas(self, ctx, tugas_id:int):

        print("COMMAND MASUK") # debug

        cursor.execute("""
        SELECT id,user_id,file_url,status
        FROM submit_tugas
        WHERE tugas_id=?
        """,(tugas_id,))

        data = cursor.fetchall()

        print(data)

        if not data:
            await ctx.send("Belum ada submission.")
            return


        msg="📄 Submission:\n\n"

        for sub_id,user_id,url,status in data:

            user = ctx.guild.get_member(user_id)

            nama = user.name if user else str(user_id)

            msg += (
            f"ID:{sub_id} | {nama} | {status}\n"
            f"{url}\n\n"
            )

        await ctx.send(msg)

    @commands.command()
    @commands.has_role("Admin")
    async def nilai(self, ctx, submit_id: int, poin: int):

        cursor.execute("""
            SELECT user_id, status FROM submit_tugas
            WHERE id=?
        """, (submit_id,))

        data = cursor.fetchone()

        if not data:
            await ctx.send("Submission tidak ditemukan.")
            return

        user_id, status = data

        if status == "approved":
            await ctx.send("Sudah dinilai sebelumnya.")
            return

        # update status
        cursor.execute("""
            UPDATE submit_tugas
            SET status='approved', nilai=?
            WHERE id=?
        """, (poin, submit_id))

        # kasih poin
        tambah_poin(user_id, poin)

        conn.commit()

        user = await self.bot.fetch_user(user_id)

        await ctx.send(f"✅ {user.name} mendapat {poin} poin!")

    @commands.command()
    @commands.has_role("Admin")
    async def tolak(self, ctx, submit_id: int):

        cursor.execute("""
            UPDATE submit_tugas
            SET status='rejected'
            WHERE id=?
        """, (submit_id,))

        conn.commit()

        await ctx.send("❌ Submission ditolak.")

async def setup(bot):
    await bot.add_cog(Tugas(bot))