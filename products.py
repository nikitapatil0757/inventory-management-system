# products.py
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
def create_product_table():
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_data (
                product_id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                quantity INT NOT NULL,
                price DECIMAL(10,2) NOT NULL,
                category VARCHAR(100) NOT NULL,
                supplier VARCHAR(100) NOT NULL
            )
        """)
        conn.commit()
    except Exception as e:
        messagebox.showerror("Error", f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- TREEVIEW DATA ----------------
def load_product_tree(tree):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("SELECT * FROM product_data")
        records = cursor.fetchall()
        tree.delete(*tree.get_children())
        for record in records:
            tree.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("Error", f"Error loading products: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- ADD PRODUCT ----------------
def add_product(entries):
    try:
        name = entries['Name'].get().strip()
        quantity = int(entries['Quantity'].get().strip())
        price = float(entries['Price'].get().strip())
        category = entries['Category'].get().strip()
        supplier = entries['Supplier'].get().strip()
    except ValueError:
        messagebox.showerror("Error", "Quantity must be integer and Price must be numeric!")
        return

    if not name or not category or not supplier:
        messagebox.showerror("Error", "Name, Category, and Supplier are required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            INSERT INTO product_data (name, quantity, price, category, supplier)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, quantity, price, category, supplier))
        conn.commit()
        messagebox.showinfo("Success", "Product added successfully!")
        load_product_tree(entries['tree'])
    except Exception as e:
        messagebox.showerror("Error", f"Error adding product: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- UPDATE PRODUCT ----------------
def update_product(entries):
    tree = entries['tree']
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a product to update!")
        return
    product_id = tree.item(selected)['values'][0]

    try:
        name = entries['Name'].get().strip()
        quantity = int(entries['Quantity'].get().strip())
        price = float(entries['Price'].get().strip())
        category = entries['Category'].get().strip()
        supplier = entries['Supplier'].get().strip()
    except ValueError:
        messagebox.showerror("Error", "Quantity must be integer and Price must be numeric!")
        return

    if not name or not category or not supplier:
        messagebox.showerror("Error", "Name, Category, and Supplier are required!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            UPDATE product_data
            SET name=%s, quantity=%s, price=%s, category=%s, supplier=%s
            WHERE product_id=%s
        """, (name, quantity, price, category, supplier, product_id))
        conn.commit()
        messagebox.showinfo("Success", "Product updated successfully!")
        load_product_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error updating product: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- DELETE PRODUCT ----------------
def delete_product(tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a product to delete!")
        return
    product_id = tree.item(selected)['values'][0]

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this product?")
    if not confirm:
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("DELETE FROM product_data WHERE product_id=%s", (product_id,))
        conn.commit()
        messagebox.showinfo("Success", "Product deleted successfully!")
        load_product_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error deleting product: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- CLEAR FORM ----------------
def clear_form(entries):
    for key, widget in entries.items():
        if key != 'tree':
            widget.delete(0, "end")

# ---------------- DOWNLOAD DATA ----------------
def download_product_data():
    try:
        db_url = "mysql+mysqlconnector://root:Nikita__30@localhost/inventory_system"
        engine = create_engine(db_url)
        df = pd.read_sql("SELECT * FROM product_data", con=engine)
        df.to_excel("product_data.xlsx", index=False)
        messagebox.showinfo("Success", "Product data downloaded as product_data.xlsx!")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed: {e}")

# ---------------- PRODUCT FORM ----------------
def product_form(window):
    create_product_table()

    frame = tk.Frame(window, width=1150, height=680, bg="white")
    frame.place(x=200, y=91)

    tk.Label(frame, text="Manage Product Details", font=("Times New Roman", 16, "bold"),
             bg="#0f4d7d", fg="white").place(x=0, y=0, relwidth=1)

    # Treeview
    tree_frame = tk.Frame(frame, bg="white")
    tree_frame.place(x=10, y=50, width=1125, height=300)

    columns = ('product_id', 'name', 'quantity', 'price', 'category', 'supplier')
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

    labels = ["Name", "Quantity", "Price", "Category", "Supplier"]
    entries = {}

    for i, label in enumerate(labels):
        tk.Label(entry_frame, text=label, font=("Times New Roman", 10, "bold"), bg="white").grid(row=i, column=0, padx=5, pady=5, sticky="w")
        entry = tk.Entry(entry_frame)
        entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
        entries[label] = entry

    entries['tree'] = tree  # Add tree for access in functions

    # Buttons
    tk.Button(frame, text="Add", bg="#0f4d7d", fg="white", width=12, command=lambda: add_product(entries)).place(x=350, y=610)
    tk.Button(frame, text="Update", bg="#0f4d7d", fg="white", width=12, command=lambda: update_product(entries)).place(x=470, y=610)
    tk.Button(frame, text="Delete", bg="#0f4d7d", fg="white", width=12, command=lambda: delete_product(tree)).place(x=590, y=610)
    tk.Button(frame, text="Clear", bg="#0f4d7d", fg="white", width=12, command=lambda: clear_form(entries)).place(x=710, y=610)
    tk.Button(frame, text="Download", bg="#0f4d7d", fg="white", width=12, command=download_product_data).place(x=830, y=610)

    load_product_tree(tree)
    return frame
