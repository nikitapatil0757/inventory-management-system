import os
import tkinter as tk
from tkinter import Frame, Label, Button, PhotoImage
from utils.db_connect import connect_database


# ---------------- IMAGE LOADER ----------------
def load_image(filename):
    """Load image from images/ folder safely"""
    path = os.path.join("images", filename)
    return PhotoImage(file=path) if os.path.exists(path) else None


# ---------------- DASHBOARD FORM ----------------
def dashboard_form(window):
    """
    Create the Dashboard frame with info cards.
    """
    frame = Frame(window, bg="#f1f5f8")
    frame.place(x=200, y=100, width=1150, height=600)

    # Subtitle
    subtitle = Label(frame, text="Welcome to Inventory Management System",
                     font=("Times New Roman", 16, "bold"),
                     bg="#f1f5f8", fg="#010c48")
    subtitle.pack(pady=10)

    # ==== Row 1 (3 Cards) ====
    emp_card = create_card(frame, 50, 70, "employee.png", "Total Employees", "#1E3D59")
    cat_card = create_card(frame, 400, 70, "category.png", "Total Categories", "#6C3483")
    sup_card = create_card(frame, 750, 70, "supplier.png", "Total Suppliers", "#006266")

    # ==== Row 2 (2 Cards) ====
    prod_card = create_card(frame, 200, 270, "product.png", "Total Products", "#CA6F1E")
    sales_card = create_card(frame, 600, 270, "sales.png", "Total Sales", "#273746")

    # Update counts from database
    update_counts(emp_card, sup_card, cat_card, prod_card, sales_card)

    return frame


# ---------------- CREATE INFO CARD ----------------
def create_card(parent, x, y, image_file, text, bg_color="#2C3E50"):
    card = Frame(parent, bg=bg_color, bd=2, relief="groove")
    card.place(x=x, y=y, width=250, height=140)

    # Icon
    img = load_image(image_file)
    if img:
        icon_label = Label(card, image=img, bg=bg_color)
        icon_label.image = img
        icon_label.place(x=10, y=30)

    # Text
    label = Label(card, text=text, font=("Times New Roman", 14, "bold"),
                  bg=bg_color, fg="white")
    label.place(x=80, y=30)

    # Count
    count_label = Label(card, text="0", font=("Times New Roman", 18, "bold"),
                        bg=bg_color, fg="#FFD700")
    count_label.place(x=80, y=70)

    card.count_label = count_label
    return card


# ---------------- UPDATE COUNTS ----------------
def update_counts(emp_card, sup_card, cat_card, prod_card, sales_card):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        tables = {
            emp_card: "employee_data",
            sup_card: "supplier_data",
            cat_card: "category_data",
            prod_card: "product_data",
            sales_card: "sales_data"
        }
        for card, table in tables.items():
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                card.count_label.config(text=str(count))
            except:
                card.count_label.config(text="0")
    except Exception as e:
        print("Dashboard update error:", e)
    finally:
        cursor.close()
        conn.close()


# ---------------- SIDEBAR ----------------
def create_sidebar(window, show_form_callback):
    sidebar = Frame(window, bg="#ffffff", width=200)
    sidebar.place(x=0, y=100, height=window.winfo_screenheight()-100)

    # Sidebar header
    Label(sidebar, text="Menu", bg="#009688", fg="white",
          font=("Times New Roman", 16, "bold"), pady=10).pack(fill="x")

    buttons = ["Dashboard", "Employees", "Suppliers", "Categories", "Products", "Sales", "Exit"]
    icons = ["dashboard.png", "employee.png", "supplier.png", "category.png",
             "product.png", "sales.png", "exit.png"]

    for i, text in enumerate(buttons):
        icon = load_image(icons[i]) if i < len(icons) else None

        btn = Button(
            sidebar,
            text="  " + text,
            image=icon,
            compound="left",
            anchor="w",
            bg="#ffffff",
            fg="#000000",
            activebackground="#009688",
            activeforeground="white",
            font=("Times New Roman", 14, "bold"),
            bd=0,
            cursor="hand2",
            relief="flat",
            command=lambda t=text: sidebar_button_click(t, show_form_callback)
        )
        btn.image = icon
        btn.pack(fill="x", pady=2, padx=5)


def sidebar_button_click(name, callback):
    # Import forms here to avoid circular imports
    from dashboard import dashboard_form
    from employee import employee_form
    from supplier import supplier_form
    from category import category_form
    from products import product_form
    from sales import sales_form

    if name == "Exit":
        # Confirm exit
        from tkinter import messagebox
        if messagebox.askyesno("Exit", "Are you sure you want to exit?"):
            callback(None)  # Clear current form if needed
            # Close main window
            import sys
            sys.exit()
        return

    mapping = {
        "Dashboard": dashboard_form,
        "Employees": employee_form,
        "Suppliers": supplier_form,
        "Categories": category_form,
        "Products": product_form,
        "Sales": sales_form
    }

    form_func = mapping.get(name)
    if form_func:
        callback(form_func)
