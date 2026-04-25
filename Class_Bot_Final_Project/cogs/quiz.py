import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import discord
from discord.ext import commands
from database import cursor, conn
from cogs.poin import tambah_poin


# ========================
# Session memory
# ========================
active_quiz={}


class Quiz(commands.Cog):
    def __init__(self, bot):
        self.bot=bot


    # ======================
    # Guru bikin quiz set
    # ======================
    @commands.command()
    @commands.has_role("Admin")
    async def buatquiz(self, ctx, *, judul):

        mapel = ctx.channel.name

        # cari quiz ke berapa di mapel ini
        cursor.execute("""
        SELECT COUNT(*)
        FROM quiz_set
        WHERE mapel=?
        """,(mapel,))

        nomor_quiz = cursor.fetchone()[0] + 1


        cursor.execute("""
        INSERT INTO quiz_set(
        mapel,
        nomor_quiz,
        judul
        )
        VALUES(?,?,?)
        """,(
        mapel,
        nomor_quiz,
        judul
        ))

        conn.commit()

        await ctx.send(
            f"✅ Quiz dibuat!\n"
            f"📚 {mapel} Quiz #{nomor_quiz}\n"
            f"Judul: {judul}"
        )

    # ======================
    # Tambah soal
    # ======================
    @commands.command()
    @commands.has_role("Admin")
    async def tambahsoal(self, ctx, quiz_id: int, *, arg):

        mapel = ctx.channel.name

        # cari internal ID quiz dari nomor quiz per mapel
        cursor.execute("""
        SELECT id
        FROM quiz_set
        WHERE mapel=? AND nomor_quiz=?
        """,(mapel, quiz_id))

        row = cursor.fetchone()

        if not row:
            await ctx.send("Quiz tidak ditemukan.")
            return

        # ambil id internal database
        quiz_id = row[0]


        try:
            soal,a,b,c,d,ans = arg.split("|")

        except:
            await ctx.send(
                "Format:\n"
                "!tambahsoal <quizid> pertanyaan|A|B|C|D|jawaban"
            )
            return


        # nomor soal berikutnya
        cursor.execute("""
        SELECT COUNT(*)
        FROM quiz_questions
        WHERE quiz_id=?
        """,(quiz_id,))

        nomor = cursor.fetchone()[0] + 1


        # insert soal
        cursor.execute("""
        INSERT INTO quiz_questions(
            quiz_id,
            nomor,
            soal,
            a,
            b,
            c,
            d,
            benar
            )
        VALUES(?,?,?,?,?,?,?,?)
        """,(
            quiz_id,
            nomor,
            soal.strip(),
            a.strip(),
            b.strip(),
            c.strip(),
            d.strip(),
            ans.strip().upper()
        ))

        conn.commit()

        await ctx.send(
            f"✅ Soal {nomor} berhasil ditambahkan."
        )

    @commands.command()
    async def importquiz(self, ctx, mapel, *, judul):

        # harus via DM
        if ctx.guild is not None:
            await ctx.send(
            "Gunakan command ini via DM bot."
            )
            return


        # cek attachment
        if not ctx.message.attachments:
            await ctx.send(
            "Lampirkan file txt soal."
            )
            return


        file=ctx.message.attachments[0]


        # baca file
        text = (await file.read()).decode("utf-8")
        lines=text.splitlines()


        # nomor quiz per mapel reset
        cursor.execute("""
        SELECT COUNT(*)
        FROM quiz_set
        WHERE mapel=?
        """,(mapel,))

        nomor_quiz=cursor.fetchone()[0]+1


        # buat quiz set
        cursor.execute("""
        INSERT INTO quiz_set(
        mapel,
        nomor_quiz,
        judul
        )
        VALUES(?,?,?)
        """,(
        mapel.lower(),
        nomor_quiz,
        judul
        ))
        quiz_id=cursor.lastrowid
        nomor=1

        for line in lines:

            if not line.strip():
                continue

            try:
                soal,a,b,c,d,ans = line.split("|")

            except:
                await ctx.send(
                f"Format salah di soal {nomor}"
                )
                return


            cursor.execute("""
            INSERT INTO quiz_questions(
            quiz_id,
            nomor,
            soal,
            a,
            b,
            c,
            d,
            benar
            )
            VALUES(?,?,?,?,?,?,?,?)
            """,(
            quiz_id,
            nomor,
            soal.strip(),
            a.strip(),
            b.strip(),
            c.strip(),
            d.strip(),
            ans.strip().upper()
            ))

            nomor+=1
        conn.commit()
        await ctx.send(
        f"""✅ Quiz berhasil diimport

        Mapel: {mapel}
        Quiz #{nomor_quiz}
        Jumlah soal: {nomor-1}

        Mulai di channel mapel:
        !startquiz {nomor_quiz}
        """
        )
    
    # ======================
    # Start live quiz
    # ======================
    @commands.command()
    @commands.has_role("Admin")
    async def startquiz(self, ctx, nomor_quiz:int):

        mapel = ctx.channel.name

        # cari internal ID quiz
        cursor.execute("""
        SELECT id
        FROM quiz_set
        WHERE mapel=? AND nomor_quiz=?
        """,(mapel, nomor_quiz))

        row = cursor.fetchone()

        if not row:
            await ctx.send("Quiz tidak ditemukan.")
            return

        quiz_id = row[0]


        # ambil soal pertama
        cursor.execute("""
        SELECT id,soal,a,b,c,d
        FROM quiz_questions
        WHERE quiz_id=?
        ORDER BY nomor
        LIMIT 1
        """,(quiz_id,))

        q=cursor.fetchone()

        if not q:
            await ctx.send("Belum ada soal.")
            return


        qid,soal,a,b,c,d = q


        active_quiz[ctx.channel.id]={
        "quiz_id":quiz_id,
        "current_question":1,
        "question_id":qid
        }


        await ctx.send(
    f"""📝 {mapel} Quiz #{nomor_quiz} dimulai!

    {soal}

    A. {a}
    B. {b}
    C. {c}
    D. {d}

    Jawab:
    !jawab A
    """
    )


    # ======================
    # siswa jawab
    # ======================
    @commands.command()
    async def jawab(self, ctx, pilihan):

        if ctx.channel.id not in active_quiz:
            await ctx.send("Tidak ada quiz aktif.")
            return

        pilihan=pilihan.upper()

        data=active_quiz[ctx.channel.id]
        qid=data['question_id']
        quiz_id=data['quiz_id']
        nomor=data['current_question']


        # sudah jawab?
        cursor.execute('''
        SELECT * FROM quiz_answers
        WHERE user_id=? AND question_id=?
        ''',(ctx.author.id,qid))

        if cursor.fetchone():
            await ctx.send("Kamu sudah jawab soal ini.")
            return


        # ambil jawaban benar
        cursor.execute('''
        SELECT benar FROM quiz_questions
        WHERE id=?
        ''',(qid,))

        benar=cursor.fetchone()[0]

        correct=1 if pilihan==benar else 0


        cursor.execute('''
        INSERT INTO quiz_answers(
        user_id,question_id,jawaban,benar
        )
        VALUES(?,?,?,?)
        ''',(
        ctx.author.id,
        qid,
        pilihan,
        correct
        ))

        if correct:
            tambah_poin(ctx.author.id,10)
            await ctx.send("✅ Benar! +10 poin")
        else:
            await ctx.send(f"❌ Salah. Jawaban benar {benar}")

        conn.commit()


    # ======================
    # Guru next soal
    # ======================
    @commands.command()
    @commands.has_role("Admin")
    async def nextsoal(self,ctx):

        if ctx.channel.id not in active_quiz:
            await ctx.send("Tidak ada quiz aktif")
            return

        data=active_quiz[ctx.channel.id]

        quiz_id=data['quiz_id']
        next_nomor=data['current_question']+1

        cursor.execute('''
        SELECT id,soal,a,b,c,d
        FROM quiz_questions
        WHERE quiz_id=? AND nomor=?
        ''',(quiz_id,next_nomor))

        q=cursor.fetchone()

        if not q:
            del active_quiz[ctx.channel.id]
            await ctx.send("🏁 Quiz selesai!")
            return

        qid,soal,a,b,c,d=q

        active_quiz[ctx.channel.id]['current_question']=next_nomor
        active_quiz[ctx.channel.id]['question_id']=qid

        await ctx.send(
f'''Soal {next_nomor}

{soal}

A. {a}
B. {b}
C. {c}
D. {d}

!jawab A
''')


    # ======================
    # lihat ranking quiz
    # ======================
    @commands.command()
    async def quizrank(self,ctx):

        cursor.execute('''
        SELECT user_id,
        SUM(benar) as score
        FROM quiz_answers
        GROUP BY user_id
        ORDER BY score DESC
        LIMIT 10
        ''')

        rows=cursor.fetchall()

        if not rows:
            await ctx.send("Belum ada data")
            return

        msg="🏆 Rank Quiz\n\n"

        for i,(uid,score) in enumerate(rows,1):
            user=await self.bot.fetch_user(uid)
            msg+=f"{i}. {user.name} - {score} benar\n"

        await ctx.send(msg)


async def setup(bot):
    await bot.add_cog(Quiz(bot))