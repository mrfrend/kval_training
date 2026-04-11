import pymysql as pms
import datetime

class Database:
    def __init__(self) -> None:
        self.conn = pms.connect(
            host="localhost",
            password="",
            user="root",
            database="training_pizzeria",
            cursorclass=pms.cursors.DictCursor,
        )

    def cursor(self):
        return self.conn.cursor()

    def commit(self):
        self.conn.commit()

    def login(self, username: str, password: str):
        with self.cursor() as cur:
            cur.execute(
                "SELECT * FROM users WHERE username = %s AND password = %s",
                [username, password],
            )
            result = cur.fetchone()
            return result

    def select(self, table_name: str):
        with self.cursor() as cur:
            cur.execute(f"SELECT * FROM {table_name}")
            return cur.fetchall()

    def insert_menu(self, name, description, price, image_path, category):
        with self.cursor() as cur:
            stmt = """
                INSERT INTO menu_items(name, description, price, image, category)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.execute(stmt, [name, description, price, image_path, category])
            self.commit()

    def update_menu(self, item_id, name, description, price, image_path, category):
        with self.cursor() as cur:
            stmt = """
                UPDATE menu_items
                SET name = %s,
                description = %s,
                price = %s,
                image = %s,
                category = %s
                WHERE id = %s
            """
            cur.execute(stmt, [name, description, price, image_path, category, item_id])
            self.commit()

    def delete(self, table_name: str, delete_id: int):
        with self.cursor() as cur:
            stmt = f"DELETE FROM {table_name} WHERE id = %s"
            cur.execute(stmt, [delete_id])
            self.commit()

    def get_orders(self, status: str | None):
        with self.cursor() as cur:
            query = """
                SELECT * FROM orders
                WHERE 1=1
            """
            params = []

            if status is not None:
                query += " AND status = %s"
                params.append(status)

            cur.execute(query, params)
            return cur.fetchall()
    
    def create_order(self, user_id: int, order_date: datetime.date, total: float, items: list[tuple[int, int]]):
        with self.cursor() as cur:
            # Создать сам заказ
            cur.execute("INSERT INTO orders (user_id, order_date, total_amount) VALUES (%s, %s, %s)", [user_id, order_date, total])
            order_id = cur.lastrowid
            
            # Добавить позиции в заказ
            for item_id, quantity in items:
                cur.execute("INSERT INTO order_items (order_id, item_id, quantity) VALUES (%s, %s, %s)", [order_id, item_id, quantity])
            
            self.commit()
            return order_id
    def get_user_orders(self, user_id: int):
        with self.cursor() as cur:
            cur.execute("SELECT * FROM orders WHERE user_id = %s", [user_id])
            return cur.fetchall()


db = Database()
