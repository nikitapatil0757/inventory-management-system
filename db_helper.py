# db_helper.py
import mysql.connector
from tkinter import messagebox

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",       # your host, e.g., "localhost"
            user="root",            # your MySQL username
            password="Nikita__30",  # your MySQL password
            database="inventory_system"  # your database name
        )
        return conn
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Connection failed: {str(e)}")
        return None


# ---------------- EXECUTE QUERIES ----------------
def db_execute(query, params=None, fetch=False):
    """
    Execute SQL query
    :param query: SQL query string
    :param params: tuple of parameters for placeholders
    :param fetch: True if SELECT query, False otherwise
    :return: query result if fetch=True, else None
    """
    conn = get_connection()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if fetch:
            result = cursor.fetchall()
            cursor.close()
            conn.close()
            return result
        else:
            conn.commit()
            cursor.close()
            conn.close()
            return None
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Query failed: {str(e)}")
        cursor.close()
        conn.close()
        return None
