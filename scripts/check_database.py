import sqlite3

conn = sqlite3.connect("../app/one_health.db")
cursor = conn.cursor()

cursor.execute("SELECT authors FROM papers LIMIT 10")

for row in cursor.fetchall():
    print(row[0])