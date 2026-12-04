# supplier.py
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
def create_supplier_table():
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS supplier_data (
                supplier_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                contact VARCHAR(30),
                email VARCHAR(100),
                address VARCHAR(255)
            )
        """)
        conn.commit()
    except Exception as e:
        messagebox.showerror("Error", f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- TREEVIEW DATA ----------------
def load_supplier_tree(tree):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("SELECT * FROM supplier_data")
        records = cursor.fetchall()
        tree.delete(*tree.get_children())
        for record in records:
            tree.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("Error", f"Error loading suppliers: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- ADD SUPPLIER ----------------
def add_supplier(entries):
    name = entries['Name'].get().strip()
    contact = entries['Contact'].get().strip()
    email = entries['Email'].get().strip()
    address = entries['Address'].get("1.0", "end").strip()

    if not name:
        messagebox.showerror("Error", "Supplier name is required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            INSERT INTO supplier_data (name, contact, email, address)
            VALUES (%s, %s, %s, %s)
        """, (name, contact, email, address))
        conn.commit()
        messagebox.showinfo("Success", "Supplier added successfully!")
        load_supplier_tree(entries['tree'])
    except Exception as e:
        messagebox.showerror("Error", f"Error adding supplier: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- UPDATE SUPPLIER ----------------
def update_supplier(entries):
    tree = entries['tree']
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a supplier to update!")
        return
    supplier_id = tree.item(selected)['values'][0]

    name = entries['Name'].get().strip()
    contact = entries['Contact'].get().strip()
    email = entries['Email'].get().strip()
    address = entries['Address'].get("1.0", "end").strip()

    if not name:
        messagebox.showerror("Error", "Supplier name is required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            UPDATE supplier_data SET name=%s, contact=%s, email=%s, address=%s
            WHERE supplier_id=%s
        """, (name, contact, email, address, supplier_id))
        conn.commit()
        messagebox.showinfo("Success", "Supplier updated successfully!")
        load_supplier_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error updating supplier: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- DELETE SUPPLIER ----------------
def delete_supplier(tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a supplier to delete!")
        return
    supplier_id = tree.item(selected)['values'][0]

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this supplier?")
    if not confirm:
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("DELETE FROM supplier_data WHERE supplier_id=%s", (supplier_id,))
        conn.commit()
        messagebox.showinfo("Success", "Supplier deleted successfully!")
        load_supplier_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error deleting supplier: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- CLEAR FORM ----------------
def clear_form(entries):
    for key, widget in entries.items():
        if key == 'Address':
            widget.delete("1.0", "end")
        elif key != 'tree':
            widget.delete(0, "end")

# ---------------- DOWNLOAD DATA ----------------
def download_supplier_data():
    try:
        db_url = "mysql+mysqlconnector://root:Nikita__30@localhost/inventory_system"
        engine = create_engine(db_url)
        df = pd.read_sql("SELECT * FROM supplier_data", con=engine)
        df.to_excel("supplier_data.xlsx", index=False)
        messagebox.showinfo("Success", "Supplier data downloaded as supplier_data.xlsx!")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed: {e}")

# ---------------- SUPPLIER FORM ----------------
def supplier_form(window):
    create_supplier_table()

    frame = tk.Frame(window, width=1150, height=680, bg="white")
    frame.place(x=200, y=91)

    tk.Label(frame, text="Manage Supplier Details", font=("Times New Roman", 16, "bold"),
             bg="#0f4d7d", fg="white").place(x=0, y=0, relwidth=1)

    # Treeview
    tree_frame = tk.Frame(frame, bg="white")
    tree_frame.place(x=10, y=50, width=1125, height=300)

    columns = ('supplier_id', 'name', 'contact', 'email', 'address')
    tree = ttk.Treeview(tree_frame, columns=columns, show='headings')
    tree.pack(fill="both", expand=True)

    for col in columns:
        tree.heading(col, text=col.upper())
        tree.column(col, width=150)

    scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side="right", fill="y")

    # Form entries
    entry_frame = tk.Frame(frame, bg="white")
    entry_frame.place(x=10, y=360, width=1125, height=240)

    labels = ["Name", "Contact", "Email", "Address"]
    entries = {}

    for i, label in enumerate(labels):
        tk.Label(entry_frame, text=label, font=("Times New Roman", 10, "bold"), bg="white").grid(row=i, column=0, padx=5, pady=5, sticky="w")
        if label == "Address":
            entry = tk.Text(entry_frame, width=40, height=3)
        else:
            entry = tk.Entry(entry_frame)
        entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
        entries[label] = entry

    entries['tree'] = tree  # Add tree to entries for easy access

    # Buttons
    tk.Button(frame, text="Add", bg="#0f4d7d", fg="white", width=12, command=lambda: add_supplier(entries)).place(x=350, y=610)
    tk.Button(frame, text="Update", bg="#0f4d7d", fg="white", width=12, command=lambda: update_supplier(entries)).place(x=470, y=610)
    tk.Button(frame, text="Delete", bg="#0f4d7d", fg="white", width=12, command=lambda: delete_supplier(tree)).place(x=590, y=610)
    tk.Button(frame, text="Clear", bg="#0f4d7d", fg="white", width=12, command=lambda: clear_form(entries)).place(x=710, y=610)
    tk.Button(frame, text="Download", bg="#0f4d7d", fg="white", width=12, command=download_supplier_data).place(x=830, y=610)

    load_supplier_tree(tree)
    return frame
