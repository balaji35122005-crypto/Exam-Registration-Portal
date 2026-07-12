"""
Run once to create the default admin account.
Usage: python create_admin.py
"""
import mysql.connector
from werkzeug.security import generate_password_hash

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'exam_portal',
    'port': 3306,
}

conn = mysql.connector.connect(**DB_CONFIG)
cur = conn.cursor()

hashed = generate_password_hash('admin123')
try:
    cur.execute(
        "INSERT INTO admins (name, email, password) VALUES (%s, %s, %s)",
        ('Super Admin', 'admin@examportal.com', hashed)
    )
    conn.commit()
    print("✅ Admin created!")
    print("   Email   : admin@examportal.com")
    print("   Password: admin123")
except mysql.connector.IntegrityError:
    print("⚠️  Admin already exists — skipping.")
finally:
    cur.close()
    conn.close()