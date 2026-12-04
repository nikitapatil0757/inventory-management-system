# sales.py
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from sqlalchemy import create_engine
import pandas as pd
import mysql.connector
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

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
def create_sales_table():
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sales_data (
                sale_id INT PRIMARY KEY AUTO_INCREMENT,
                product_id INT,
                quantity INT,
                total_price DECIMAL(10,2),
                sale_date DATETIME,
                FOREIGN KEY (product_id) REFERENCES product_data(product_id)
                ON DELETE CASCADE ON UPDATE CASCADE
            )
        """)
        conn.commit()
    except Exception as e:
        messagebox.showerror("Error", f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- TREEVIEW DATA ----------------
def load_sales_tree(tree):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("SELECT * FROM sales_data")
        records = cursor.fetchall()
        tree.delete(*tree.get_children())
        for record in records:
            tree.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("Error", f"Error loading sales data: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- ADD SALE ----------------
def add_sale(entries):
    try:
        product_id = int(entries['Product ID'].get().strip())
        quantity = int(entries['Quantity'].get().strip())
        total_price = float(entries['Total Price'].get().strip())
        sale_date = entries['Sale Date'].get().strip()
        if not sale_date:
            sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        messagebox.showerror("Error", "Product ID, Quantity must be integer and Total Price must be numeric!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return

    try:
        # Check product and available stock
        cursor.execute("SELECT name, quantity, price FROM product_data WHERE product_id=%s", (product_id,))
        product = cursor.fetchone()
        if not product:
            messagebox.showerror("Error", f"Product ID {product_id} does not exist!")
            return

        product_name, available_qty, product_price = product
        if quantity > available_qty:
            messagebox.showerror("Error", f"Not enough stock! Available: {available_qty}")
            return

        # Insert sale record
        cursor.execute("""
            INSERT INTO sales_data (product_id, quantity, total_price, sale_date)
            VALUES (%s, %s, %s, %s)
        """, (product_id, quantity, total_price, sale_date))

        # Update product stock
        new_stock = available_qty - quantity
        cursor.execute("UPDATE product_data SET quantity=%s WHERE product_id=%s", (new_stock, product_id))
        conn.commit()

        messagebox.showinfo("Success", "Sale added and stock updated successfully!")
        load_sales_tree(entries['tree'])

        # Generate PDF bill
        generate_bill(product_name, quantity, product_price, total_price, sale_date)

    except Exception as e:
        messagebox.showerror("Error", f"Error adding sale: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- GENERATE BILL (PDF) ----------------
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime
from tkinter import messagebox

def generate_bill(product_name, quantity, product_price, total_price, sale_date):
    try:
        # Convert values safely
        try:
            quantity = int(quantity)
            product_price = float(product_price)
            total_price = float(total_price)
        except ValueError:
            messagebox.showerror("Error", "Quantity and prices must be numeric!")
            return

        # ---------- Ensure 'bills' folder exists ----------
        bill_folder = "bills"
        if not os.path.exists(bill_folder):
            os.makedirs(bill_folder)

        # ---------- Generate filename with folder path ----------
        filename = os.path.join(bill_folder, f"bill_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")

        # ---------- Create PDF canvas ----------
        c = canvas.Canvas(filename, pagesize=A4)
        width, height = A4
        y = height - 60

        # ---------- HEADER ----------
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(width / 2, y, "INVENTORY SALES BILL")
        y -= 50

        c.setFont("Helvetica", 12)
        c.drawString(50, y, f"Date & Time: {sale_date}")
        y -= 30
        c.drawString(50, y, f"Product Name: {product_name}")
        y -= 20
        c.drawString(50, y, f"Quantity: {quantity}")
        y -= 20
        c.drawString(50, y, f"Unit Price: ₹{product_price:.2f}")
        y -= 30

        # ---------- TOTAL ----------
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, f"Total Amount: ₹{total_price:.2f}")
        y -= 50

        # ---------- FOOTER ----------
        c.setFont("Helvetica-Oblique", 12)
        c.drawCentredString(width / 2, y, "Thank you for your purchase!")
        y -= 20
        c.drawCentredString(width / 2, y, "Visit Again!")

        # Save file
        c.showPage()
        c.save()

        messagebox.showinfo("Bill Generated", f"Bill saved successfully in '{bill_folder}' folder\n\nFile: {filename}")

    except Exception as e:
        messagebox.showerror("Error", f"Bill generation failed: {e}")
# ---------------- MANUAL BILL BUTTON ----------------
def manual_bill(entries):
    tree = entries['tree']
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a sale to generate bill!")
        return

    record = tree.item(selected)['values']
    sale_id, product_id, qty, total_price, sale_date = record

    cursor, conn = connect_database()
    cursor.execute("SELECT name, price FROM product_data WHERE product_id=%s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()

    if not product:
        messagebox.showerror("Error", "Product not found!")
        return

    product_name, product_price = product
    generate_bill(product_name, qty, product_price, total_price, sale_date)

# ---------------- UPDATE SALE ----------------
def update_sale(entries):
    tree = entries['tree']
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a sale to update!")
        return
    sale_id = tree.item(selected)['values'][0]

    try:
        product_id = int(entries['Product ID'].get().strip())
        quantity = int(entries['Quantity'].get().strip())
        total_price = float(entries['Total Price'].get().strip())
        sale_date = entries['Sale Date'].get().strip()
        if not sale_date:
            sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        messagebox.showerror("Error", "Product ID, Quantity must be integer and Total Price must be numeric!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return

    try:
        cursor.execute("SELECT * FROM product_data WHERE product_id=%s", (product_id,))
        if cursor.fetchone() is None:
            messagebox.showerror("Error", f"Product ID {product_id} does not exist!")
            return

        cursor.execute("""
            UPDATE sales_data
            SET product_id=%s, quantity=%s, total_price=%s, sale_date=%s
            WHERE sale_id=%s
        """, (product_id, quantity, total_price, sale_date, sale_id))
        conn.commit()

        messagebox.showinfo("Success", "Sale updated successfully!")
        load_sales_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error updating sale: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- DELETE SALE ----------------
def delete_sale(tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a sale to delete!")
        return
    sale_id = tree.item(selected)['values'][0]

    confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this sale?")
    if not confirm:
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return

    try:
        cursor.execute("DELETE FROM sales_data WHERE sale_id=%s", (sale_id,))
        conn.commit()
        messagebox.showinfo("Success", "Sale deleted successfully!")
        load_sales_tree(tree)
    except Exception as e:
        messagebox.showerror("Error", f"Error deleting sale: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- CLEAR FORM ----------------
def clear_form(entries):
    for key, widget in entries.items():
        if key != 'tree':
            widget.delete(0, "end")
    entries['Sale Date'].insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# ---------------- DOWNLOAD DATA ----------------
def download_sales_data():
    try:
        db_url = "mysql+mysqlconnector://root:Nikita__30@localhost/inventory_system"
        engine = create_engine(db_url)
        df = pd.read_sql("SELECT * FROM sales_data", con=engine)
        df.to_excel("sales_data.xlsx", index=False)
        messagebox.showinfo("Success", "Sales data downloaded as sales_data.xlsx!")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed: {e}")

# ---------------- SALES FORM ----------------
def sales_form(window):
    create_sales_table()

    frame = tk.Frame(window, width=1150, height=680, bg="white")
    frame.place(x=200, y=91)

    tk.Label(frame, text="Manage Sales", font=("Times New Roman", 16, "bold"),
             bg="#0f4d7d", fg="white").place(x=0, y=0, relwidth=1)

    # Treeview
    tree_frame = tk.Frame(frame, bg="white")
    tree_frame.place(x=10, y=50, width=1125, height=300)

    columns = ('sale_id', 'product_id', 'quantity', 'total_price', 'sale_date')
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

    labels = ["Product ID", "Quantity", "Total Price", "Sale Date"]
    entries = {}

    for i, label in enumerate(labels):
        tk.Label(entry_frame, text=label, font=("Times New Roman", 10, "bold"), bg="white").grid(row=i, column=0, padx=5, pady=5, sticky="w")
        entry = tk.Entry(entry_frame)
        entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
        if label == "Sale Date":
            entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        entries[label] = entry

    entries['tree'] = tree

    # Buttons
    tk.Button(frame, text="Add", bg="#0f4d7d", fg="white", width=12, command=lambda: add_sale(entries)).place(x=290, y=610)
    tk.Button(frame, text="Update", bg="#0f4d7d", fg="white", width=12, command=lambda: update_sale(entries)).place(x=410, y=610)
    tk.Button(frame, text="Delete", bg="#0f4d7d", fg="white", width=12, command=lambda: delete_sale(tree)).place(x=530, y=610)
    tk.Button(frame, text="Clear", bg="#0f4d7d", fg="white", width=12, command=lambda: clear_form(entries)).place(x=650, y=610)
    tk.Button(frame, text="Download", bg="#0f4d7d", fg="white", width=12, command=download_sales_data).place(x=770, y=610)
    tk.Button(frame, text="Generate Bill", bg="#0f4d7d", fg="white", width=12, command=lambda: manual_bill(entries)).place(x=890, y=610)

    load_sales_tree(tree)
    return frame
