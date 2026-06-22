import pymysql

try:
    conn = pymysql.connect(host='127.0.0.1', user='root', password='')
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS commission_engine CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    print("Successfully created or verified database 'commission_engine'.")
    conn.close()
except Exception as e:
    print(f"Error creating database: {e}")
