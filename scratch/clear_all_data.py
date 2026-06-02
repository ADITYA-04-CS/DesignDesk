"""
Clear ALL data from the DesignDesk database.
Deletes data from every table in the correct order (respecting foreign keys).
"""
import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app',
    'cursorclass': pymysql.cursors.DictCursor
}

# Tables in order: children first, then parents (respecting FK constraints)
TABLES_TO_CLEAR = [
    'project_expenses',
    'payments',
    'milestones',
    'messages',
    'files',
    'projects',
    'inquiries',
    'inventory',
    'users',
]

def main():
    conn = pymysql.connect(**db_config)
    try:
        with conn.cursor() as cur:
            # Temporarily disable FK checks so order doesn't matter
            cur.execute("SET FOREIGN_KEY_CHECKS = 0")

            for table in TABLES_TO_CLEAR:
                try:
                    cur.execute(f"SELECT COUNT(*) AS cnt FROM `{table}`")
                    count = cur.fetchone()['cnt']
                    cur.execute(f"DELETE FROM `{table}`")
                    print(f"  [OK] {table}: deleted {count} rows")
                except pymysql.err.ProgrammingError:
                    print(f"  [SKIP] {table}: table does not exist, skipping")

            cur.execute("SET FOREIGN_KEY_CHECKS = 1")
            conn.commit()

        print("\n[DONE] All data cleared successfully!")
    finally:
        conn.close()

if __name__ == '__main__':
    main()
