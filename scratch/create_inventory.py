import pymysql

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '721200404',
    'database': 'db_workbench_app'
}

sql = """
CREATE TABLE IF NOT EXISTS inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    designer_id INT NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) DEFAULT 'Material',
    quantity INT DEFAULT 0,
    unit VARCHAR(20) DEFAULT 'units',
    status VARCHAR(20) DEFAULT 'In Stock',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (designer_id) REFERENCES users(id) ON DELETE CASCADE
)
"""

try:
    connection = pymysql.connect(**db_config)
    with connection.cursor() as cursor:
        cursor.execute(sql)
        connection.commit()
        print("Successfully created inventory table.")
    connection.close()
except Exception as e:
    print(f"Error: {e}")
