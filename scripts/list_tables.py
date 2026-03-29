import sqlite3

conn = sqlite3.connect("data/structured/company.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

conn.close()

print("Tables in database:")
for t in tables:
    print("-", t[0])
