import pymysql
import os

try:
    print("Connecting to DB...")
    conn = pymysql.connect(host='127.0.0.1', user='root', password='')
    cursor = conn.cursor()
    print("Dropping DB...")
    cursor.execute("DROP DATABASE IF EXISTS commission_engine;")
    print("Creating DB...")
    cursor.execute("CREATE DATABASE commission_engine CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    conn.close()
    print("DB rebuilt successfully. Running migrations...")
    os.system("python manage.py makemigrations")
    os.system("python manage.py migrate")
    print("Running create_admin.py...")
    os.system("python create_admin.py")
    print("All done!")
except Exception as e:
    print(f"Error: {e}")
