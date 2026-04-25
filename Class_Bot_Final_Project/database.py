import sqlite3
import os

# bikin folder data kalau belum ada
if not os.path.exists("data"):
    os.makedirs("data")

# koneksi database
conn = sqlite3.connect("data/sekolah.db")
cursor = conn.cursor()

def setup_database():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS materi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mapel_id INTEGER,
        file_url TEXT,
        poin INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS baca_materi (
        user_id INTEGER,
        materi_id INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS skor (
        user_id INTEGER,
        poin INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quiz (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        materi_id INTEGER,
        soal TEXT,
        jawaban TEXT,
        poin INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mapel (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tugas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mapel_id INTEGER,
        deskripsi TEXT,
        deadline INTEGER,
        poin INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS submit_tugas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        tugas_id INTEGER,
        file_url TEXT,
        status TEXT DEFAULT 'pending',
        nilai INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jadwal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mapel TEXT,
    hari TEXT,
    jam TEXT,
    channel_id INTEGER
    )
    """)

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quiz_set(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mapel TEXT,
    nomor_quiz INTEGER,
    judul TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quiz_questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER,
    nomor INTEGER,
    soal TEXT,
    a TEXT,
    b TEXT,
    c TEXT,
    d TEXT,
    benar TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS quiz_answers(
    user_id INTEGER,
    question_id INTEGER,
    jawaban TEXT,
    benar INTEGER
    )
    ''')

conn.commit()