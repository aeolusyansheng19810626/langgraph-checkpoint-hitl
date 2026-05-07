import sqlite3
import os

DB_PATH = "demo.db"

def init_db():
    """初始化数据库并插入演示数据"""
    if os.path.exists(DB_PATH):
        # 为了演示的一致性，每次重启不一定要删除，但如果需要清空可以放开下面的注释
        # os.remove(DB_PATH)
        pass

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. 创建员工表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            salary REAL NOT NULL
        )
    ''')

    # 2. 创建产品表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')

    # 3. 创建订单表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            amount REAL NOT NULL,
            order_date DATE NOT NULL
        )
    ''')

    # 检查是否已有数据，如果没有则插入演示数据
    cursor.execute("SELECT COUNT(*) FROM employees")
    if cursor.fetchone()[0] == 0:
        employees_data = [
            ("Alice", "Engineering", 85000),
            ("Bob", "Sales", 60000),
            ("Charlie", "Engineering", 90000),
            ("David", "HR", 55000)
        ]
        cursor.executemany("INSERT INTO employees (name, department, salary) VALUES (?, ?, ?)", employees_data)

    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        products_data = [
            ("Laptop", "Electronics", 1200),
            ("Mouse", "Electronics", 25),
            ("Desk", "Furniture", 300),
            ("Chair", "Furniture", 150)
        ]
        cursor.executemany("INSERT INTO products (name, category, price) VALUES (?, ?, ?)", products_data)

    cursor.execute("SELECT COUNT(*) FROM orders")
    if cursor.fetchone()[0] == 0:
        orders_data = [
            ("Eve", 1500, "2024-01-15"),
            ("Frank", 50, "2024-02-20"),
            ("Grace", 350, "2024-03-10"),
            ("Heidi", 2000, "2023-11-05")
        ]
        cursor.executemany("INSERT INTO orders (customer_name, amount, order_date) VALUES (?, ?, ?)", orders_data)

    conn.commit()
    conn.close()

def execute_query(query: str) -> str:
    """执行 SQL 查询并返回结果字符串"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(query)
        
        # 判断是 SELECT 还是其他操作
        if query.strip().upper().startswith("SELECT"):
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            conn.close()
            
            if not rows:
                return "查询执行成功，但没有返回结果。"
            
            # 格式化输出
            result_lines = [", ".join(columns)]
            for row in rows:
                result_lines.append(", ".join(str(item) for item in row))
            return "\n".join(result_lines)
        else:
            conn.commit()
            rowcount = cursor.rowcount
            conn.close()
            return f"执行成功。受影响的行数: {rowcount}"
            
    except Exception as e:
        return f"SQL 执行错误: {str(e)}"

def reset_db():
    """重置数据库，清空现有表并重新插入演示数据"""
    if os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS employees")
        cursor.execute("DROP TABLE IF EXISTS products")
        cursor.execute("DROP TABLE IF EXISTS orders")
        conn.commit()
        conn.close()
    init_db()

if __name__ == "__main__":
    init_db()
    print("数据库初始化完成。")
