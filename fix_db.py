"""
fix_db.py
Repairs the corrupted commission_engine MySQL database by:
1. Dropping every table individually (bypassing InnoDB orphan-file errors)
2. Dropping the database
3. Recreating it fresh
4. Running all Django migrations
5. Recreating the admin user
"""
import pymysql
import os
import sys

HOST = '127.0.0.1'
USER = 'root'
PASSWORD = ''
DB_NAME = 'commission_engine'


def run(sql, conn, msg=None):
    if msg:
        print(f"  → {msg}")
    with conn.cursor() as cur:
        cur.execute(sql)


def main():
    # ── Step 1: Drop all individual tables ───────────────────────────
    print("\n[1/4] Connecting and dropping all tables...")
    try:
        conn = pymysql.connect(host=HOST, user=USER, password=PASSWORD,
                               db=DB_NAME, charset='utf8mb4')
    except pymysql.err.OperationalError as e:
        # DB may not exist at all — skip to recreation
        print(f"  Could not connect to {DB_NAME}: {e}")
        print("  Skipping table-drop phase.\n")
        conn = None

    if conn:
        with conn.cursor() as cur:
            cur.execute("SET foreign_key_checks = 0;")
            cur.execute(
                "SELECT table_name FROM information_schema.tables "
                f"WHERE table_schema = '{DB_NAME}';"
            )
            tables = [row[0] for row in cur.fetchall()]

        if tables:
            print(f"  Found {len(tables)} table(s): {', '.join(tables)}")
            with conn.cursor() as cur:
                cur.execute("SET foreign_key_checks = 0;")
                for t in tables:
                    try:
                        cur.execute(f"DROP TABLE IF EXISTS `{t}`;")
                        print(f"  ✓ Dropped {t}")
                    except Exception as drop_err:
                        print(f"  ✗ Could not drop {t}: {drop_err}")
            conn.commit()
        else:
            print("  No tables found — DB is already empty.")

        conn.close()

    # ── Step 2: Drop the database ─────────────────────────────────────
    print("\n[2/4] Dropping database...")
    try:
        conn2 = pymysql.connect(host=HOST, user=USER, password=PASSWORD,
                                charset='utf8mb4')
        with conn2.cursor() as cur:
            cur.execute(f"DROP DATABASE IF EXISTS `{DB_NAME}`;")
            print(f"  ✓ Dropped database {DB_NAME}")
        conn2.commit()
        conn2.close()
    except Exception as e:
        print(f"  ✗ Drop failed: {e}")
        print("  Continuing anyway...")

    # ── Step 3: Recreate the database ────────────────────────────────
    print("\n[3/4] Recreating database...")
    conn3 = pymysql.connect(host=HOST, user=USER, password=PASSWORD,
                            charset='utf8mb4')
    with conn3.cursor() as cur:
        cur.execute(
            f"CREATE DATABASE `{DB_NAME}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
        )
        print(f"  ✓ Created {DB_NAME}")
    conn3.commit()
    conn3.close()

    # ── Step 4: Run migrations ────────────────────────────────────────
    print("\n[4/4] Running Django migrations...")
    ret = os.system("python manage.py migrate")
    if ret != 0:
        print("  ✗ Migration failed! Check the output above.")
        sys.exit(1)

    print("\n[5/5] Recreating admin user...")
    os.system("python create_admin.py")

    print("\n✅ Database rebuilt successfully. You can now run: python manage.py runserver")


if __name__ == '__main__':
    main()
