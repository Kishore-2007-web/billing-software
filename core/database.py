import sqlite3
import os

class DatabaseManager:
    def __init__(self, db_path="Database/store.db"):
        self.db_path = os.path.abspath(db_path)
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            # check if db path exists
            if not os.path.exists(os.path.dirname(self.db_path)):
                os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False

    def close(self):
        if self.connection:
            self.connection.close()

    def execute_query(self, query, parameters=None):
        if self.connect():
            try:
                if parameters:
                    self.cursor.execute(query, parameters)
                else:
                    self.cursor.execute(query)
                self.connection.commit()
                return True
            except Exception as e:
                print(f"Query error: {e}")
                return False
            finally:
                self.close()
        return False

    def fetch_all(self, query, parameters=None):
        if self.connect():
            try:
                if parameters:
                    self.cursor.execute(query, parameters)
                else:
                    self.cursor.execute(query)
                results = self.cursor.fetchall()
                return results
            except Exception as e:
                print(f"Fetch error: {e}")
                return []
            finally:
                self.close()
        return []

    def fetch_one(self, query, parameters=None):
        if self.connect():
            try:
                if parameters:
                    self.cursor.execute(query, parameters)
                else:
                    self.cursor.execute(query)
                result = self.cursor.fetchone()
                return result
            except Exception as e:
                print(f"Fetch one error: {e}")
                return None
            finally:
                self.close()
        return None

    # ---- Helpers for specific tables ----

    def get_available_product_id(self):
        result = self.fetch_one("SELECT MAX(CAST(product_id AS INTEGER)) FROM inventory")
        if not result or result[0] is None:
            return 1
        return int(result[0]) + 1

    def get_available_emp_id(self):
        result = self.fetch_one("SELECT MAX(CAST(emp_id AS INTEGER)) FROM employee")
        if not result or result[0] is None:
            return 1
        return int(result[0]) + 1

    def authenticate_user(self, username, hashed_password):
        query = "SELECT * FROM employee WHERE emp_username = ? AND emp_password = ?"
        return self.fetch_one(query, (username, hashed_password))

    def get_inventory(self, search_key=None):
        # We will retrieve columns strictly in the order previously expected if we map them
        if search_key:
            query = f"""SELECT * FROM inventory WHERE product_id LIKE '%{search_key}%' 
                        OR product_name LIKE '%{search_key}%' 
                        OR product_brand LIKE '%{search_key}%' 
                        OR product_size LIKE '%{search_key}%'"""
            return self.fetch_all(query)
        else:
            return self.fetch_all("SELECT * FROM inventory")

db = DatabaseManager()
