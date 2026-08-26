import pyodbc
import pandas as pd
from typing import Optional

from dotenv import load_dotenv

load_dotenv(dotenv_path=".env")


class LiqDB:

    def __init__(self, server: str, database: str, login: str, password: str,
                 driver: str = "ODBC Driver 17 for SQL Server"):
        if not login or not password:
            raise ValueError("DB login and password must not be empty")
        self.server = server
        self.database = database
        self.login = login
        self.password = password
        self.driver = driver
        self.conn = None
        self.cursor = None

    def connect(self):
        if self.conn is not None:
            self.close()
        self.conn = pyodbc.connect(
            f"DRIVER={{{self.driver}}};"
            f"SERVER={self.server};"
            f"DATABASE={self.database};"
            f"UID={self.login};"
            f"PWD={self.password};"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        )
        self.cursor = self.conn.cursor()

    def close(self):
        if self.cursor is not None:
            self.cursor.close()
            self.cursor = None
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def execute(self, sql_query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        if self.cursor is None:
            raise RuntimeError("Not connected. Call connect() or use as a context manager.")
        try:
            self.cursor.execute(sql_query, params or ())
            data = self.cursor.fetchall()
            columns = [col[0] for col in self.cursor.description]
            return pd.DataFrame.from_records(data, columns=columns)
        except Exception as e:
            print(f"Query failed: {e}")
            return pd.DataFrame()
