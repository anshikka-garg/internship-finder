import sqlite3
import os


# delete old db if exists
if os.path.exists("database.db"):
    os.remove("database.db")

conn = sqlite3.connect("database.db")
cur = conn.cursor()

# USERS
cur.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    role TEXT
)
""")

# INTERNSHIPS
cur.execute("""
CREATE TABLE internships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT
)
""")

# APPLICATIONS
cur.execute("""
CREATE TABLE applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    internship_id INTEGER,
    status TEXT
)
""")

# NOTIFICATIONS
cur.execute("""
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    message TEXT,
    is_read INTEGER DEFAULT 0
)
""")

# SEED DATA
cur.execute("INSERT INTO users (username, role) VALUES ('admin','admin')")
cur.execute("INSERT INTO users (username, role) VALUES ('student','user')")

cur.execute("""
INSERT INTO internships (title, description)
VALUES ('Python Intern','Backend development using Flask')
""")

conn.commit()
conn.close()

print("DB RESET & UPDATED SUCCESSFULLY")
