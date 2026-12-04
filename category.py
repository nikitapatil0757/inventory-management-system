# category.py
import tkinter as tk
from tkinter import ttk, messagebox
from sqlalchemy import create_engine
import pandas as pd
import mysql.connector

# ---------------- DATABASE CONNECTION ----------------
def connect_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Nikita__30",
            database="inventory_system"
        )
        cursor = conn.cursor()
        return cursor, conn
    except Exception as e:
        messagebox.showerror("Error", f"Database connection failed: {e}")
        return None, None

# ---------------- CREATE TABLE ----------------
def create_category_table():
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS category_data (
                category_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                description VARCHAR(255)
            )
        """)
        conn.commit()
    except Exception as e:
        messagebox.showerror("Error", f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- TREEVIEW DATA ----------------
def load_category_tree(tree):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("SELECT * FROM category_data")
        records = cursor.fetchall()
        tree.delete(*tree.get_children())
        for record in records:
            tree.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("Error", f"Error loading categories: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- ADD CATEGORY ----------------
def add_category(entries):
    name = entries['Name'].get().strip()
    description = entries['Description'].get("1.0", "end").strip()

    if not name:
        messagebox.showerror("Error", "Category name is required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("INSERT INTO category_data (name, description) VALUES (%s, %s)", (name, description))
        conn.commit()
        messagebox.showinfo("Success", "Category added successfully!")
        load_category_tree(entries['tree'])
    except Exception as e:
        messagebox.showerror("Error", f"Error adding category: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- UPDATE CATEGORY ----------------
def update_category(entries):
    tree = entries['tree']
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a category to update!")
        return
    category_id = tree.item(selected)['values'][0]

    name = entries['Name'].get().strip()
    description = entries['Description'].get("1.0", "end").strip()

    if not name:
        messagebox.showerror("Error", "Category name is required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("UPDATE category_data SET name=%s, description=%s WHERE category_id=%s", 
                       (name, description, category_id))
        conn.commit()
        messagebox.showinfo("Success", "Category updated successfully!")
        load_category_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error updating category: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- DELETE CATEGORY ----------------
def delete_category(tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a category to delete!")
        return
    category_id = tree.item(selected)['values'][0]

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this category?")
    if not confirm:
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("DELETE FROM category_data WHERE category_id=%s", (category_id,))
        conn.commit()
        messagebox.showinfo("Success", "Category deleted successfully!")
        load_category_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error deleting category: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- CLEAR FORM ----------------
def clear_form(entries):
    for key, widget in entries.items():
        if key == 'Description':
            widget.delete("1.0", "end")
        elif key != 'tree':
            widget.delete(0, "end")

# ---------------- DOWNLOAD DATA ----------------
def download_category_data():
    try:
        db_url = "mysql+mysqlconnector://root:Nikita__30@localhost/inventory_system"
        engine = create_engine(db_url)
        df = pd.read_sql("SELECT * FROM category_data", con=engine)
        df.to_excel("category_data.xlsx", index=False)
        messagebox.showinfo("Success", "Category data downloaded as category_data.xlsx!")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed: {e}")

# ---------------- CATEGORY FORM ----------------
def category_form(window):
    create_category_table()

    frame = tk.Frame(window, width=1150, height=680, bg="white")
    frame.place(x=200, y=91)

    tk.Label(frame, text="Manage Category Details", font=("Times New Roman", 16, "bold"),
             bg="#0f4d7d", fg="white").place(x=0, y=0, relwidth=1)

    # Treeview
    tree_frame = tk.Frame(frame, bg="white")
    tree_frame.place(x=10, y=50, width=1125, height=300)

    columns = ('category_id', 'name', 'description')
    tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
    tree.pack(fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col.upper())
        tree.column(col, width=200)

    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # Form entries
    entry_frame = tk.Frame(frame, bg="white")
    entry_frame.place(x=10, y=360, width=1125, height=240)

    labels = ["Name", "Description"]
    entries = {}

    for i, label in enumerate(labels):
        tk.Label(entry_frame, text=label, font=("Times New Roman", 10, "bold"), bg="white").grid(row=i, column=0, padx=5, pady=5, sticky="w")
        if label == "Description":
            entry = tk.Text(entry_frame, width=40, height=3)
        else:
            entry = tk.Entry(entry_frame)
        entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
        entries[label] = entry

    entries['tree'] = tree  # Add tree to entries for easy access

    # Buttons
    tk.Button(frame, text="Add", bg="#0f4d7d", fg="white", width=12, command=lambda: add_category(entries)).place(x=350, y=610)
    tk.Button(frame, text="Update", bg="#0f4d7d", fg="white", width=12, command=lambda: update_category(entries)).place(x=470, y=610)
    tk.Button(frame, text="Delete", bg="#0f4d7d", fg="white", width=12, command=lambda: delete_category(tree)).place(x=590, y=610)
    tk.Button(frame, text="Clear", bg="#0f4d7d", fg="white", width=12, command=lambda: clear_form(entries)).place(x=710, y=610)
    tk.Button(frame, text="Download", bg="#0f4d7d", fg="white", width=12, command=download_category_data).place(x=830, y=610)

    load_category_tree(tree)
    return frame
