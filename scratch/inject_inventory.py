import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app'
}

items = [
    ('Italian Marble', 350, 'sqft', 'In Stock'),
    ('Teak Veneer', 42, 'sqft', 'Low Stock'),
    ('Pendants', 22, 'units', 'In Stock'),
    ('Linen Fabric', 8, 'm', 'Low Stock'),
    ('Cement', 120, 'bags', 'In Stock')
]

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        # Get admin id
        cursor.execute("SELECT id FROM users WHERE role='admin' LIMIT 1")
        admin = cursor.fetchone()
        if admin:
            admin_id = admin[0]
            # Clear existing items for this admin just in case
            cursor.execute("DELETE FROM inventory WHERE designer_id=%s", (admin_id,))
            for item in items:
                cursor.execute(
                    "INSERT INTO inventory (designer_id, item_name, quantity, unit, status) VALUES (%s, %s, %s, %s, %s)",
                    (admin_id, item[0], item[1], item[2], item[3])
                )
            connection.commit()
            print("Successfully populated dummy inventory data.")
    connection.close()
except Exception as e:
    print(f"Error: {e}")
