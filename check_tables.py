import sqlite3

# Connect to your database (change path if needed)
conn = sqlite3.connect(r"C:\Users\Lenovo\OneDrive\Documents\OLA\Ola_database.db")
cursor = conn.cursor()

# Show all tables in the database
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("Tables in database:", tables)

conn.close()
