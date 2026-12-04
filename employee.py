# employee.py
from tkinter import *
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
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
        messagebox.showerror("Error", f"Database connectivity issue: {e}")
        return None, None

# ---------------- CREATE TABLE ----------------
def create_employee_table():
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employee_data (
                empid INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100),
                gender VARCHAR(50),
                dob DATE,
                contact VARCHAR(30),
                employment_type VARCHAR(50),
                education VARCHAR(50),
                work_shift VARCHAR(50),
                address VARCHAR(255),
                doj DATE,
                salary DECIMAL(10,2),
                user_type VARCHAR(50),
                password VARCHAR(50)
            )
        """)
        conn.commit()
    except Exception as e:
        messagebox.showerror("Error", f"Error creating table: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- TREEVIEW ----------------
def load_employee_tree(tree):
    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("SELECT * FROM employee_data")
        records = cursor.fetchall()
        tree.delete(*tree.get_children())
        for record in records:
            tree.insert("", END, values=record)
    except Exception as e:
        messagebox.showerror("Error", f"Error fetching data: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- ADD EMPLOYEE ----------------
def add_employee(entries):
    values = []
    for w in entries:
        if isinstance(w, Text):
            values.append(w.get("1.0", END).strip())
        else:
            values.append(w.get().strip())

    dob_idx, doj_idx = 3, 9
    try:
        values[dob_idx] = datetime.strptime(values[dob_idx], "%d/%m/%Y").strftime("%Y-%m-%d")
        values[doj_idx] = datetime.strptime(values[doj_idx], "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception as e:
        messagebox.showerror("Error", f"Invalid date format: {e}")
        return

    name, email, gender, dob, contact, emp_type, education, work_shift, address, doj, salary, user_type, password = values

    try:
        salary = float(salary) if salary else 0.0
    except ValueError:
        messagebox.showerror("Error", "Salary must be a valid number!")
        return

    if not all([name, gender, contact, emp_type, education, work_shift, address, user_type, password]):
        messagebox.showerror("Error", "All required fields must be filled!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            INSERT INTO employee_data
            (name,email,gender,dob,contact,employment_type,education,work_shift,address,doj,salary,user_type,password)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (name,email,gender,dob,contact,emp_type,education,work_shift,address,doj,salary,user_type,password))
        conn.commit()
        load_employee_tree(employee_treeview)
        messagebox.showinfo("Success", "Employee added successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Error adding employee: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- UPDATE EMPLOYEE ----------------
def update_employee(entries, tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a record to update!")
        return
    empid = tree.item(selected)['values'][0]

    values = [w.get() if not isinstance(w, Text) else w.get("1.0", END).strip() for w in entries]
    dob_idx, doj_idx = 3, 9
    try:
        values[dob_idx] = datetime.strptime(values[dob_idx], "%d/%m/%Y").strftime("%Y-%m-%d")
        values[doj_idx] = datetime.strptime(values[doj_idx], "%d/%m/%Y").strftime("%Y-%m-%d")
    except Exception as e:
        messagebox.showerror("Error", f"Invalid date format: {e}")
        return

    name, email, gender, dob, contact, emp_type, education, work_shift, address, doj, salary, user_type, password = values
    try:
        salary = float(salary) if salary else 0.0
    except ValueError:
        messagebox.showerror("Error", "Salary must be a valid number!")
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("""
            UPDATE employee_data SET
            name=%s,email=%s,gender=%s,dob=%s,contact=%s,employment_type=%s,
            education=%s,work_shift=%s,address=%s,doj=%s,salary=%s,user_type=%s,password=%s
            WHERE empid=%s
        """, (name,email,gender,dob,contact,emp_type,education,work_shift,address,doj,salary,user_type,password,empid))
        conn.commit()
        load_employee_tree(tree)
        messagebox.showinfo("Success", "Employee updated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Error updating employee: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- DELETE EMPLOYEE ----------------
def delete_employee(tree):
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a record to delete!")
        return
    empid = tree.item(selected)['values'][0]

    if not messagebox.askyesno("Confirm", "Are you sure you want to delete this employee?"):
        return

    cursor, conn = connect_database()
    if not cursor or not conn:
        return
    try:
        cursor.execute("DELETE FROM employee_data WHERE empid=%s", (empid,))
        conn.commit()
        load_employee_tree(tree)
        messagebox.showinfo("Success", "Employee deleted successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Error deleting employee: {e}")
    finally:
        cursor.close()
        conn.close()

# ---------------- CLEAR FORM ----------------
def clear_form(entries):
    for entry in entries:
        if isinstance(entry, Text):
            entry.delete("1.0", END)
        elif isinstance(entry, ttk.Combobox):
            entry.set("SELECT")
        else:
            entry.delete(0, END)

# ---------------- DOWNLOAD DATA ----------------
def download_employee_data():
    try:
        engine = create_engine("mysql+mysqlconnector://root:Nikita__30@localhost/inventory_system")
        df = pd.read_sql("SELECT * FROM employee_data", con=engine)
        df.to_excel("employee_data.xlsx", index=False)
        messagebox.showinfo("Success", "Employee data downloaded as employee_data.xlsx!")
    except Exception as e:
        messagebox.showerror("Error", f"Download failed: {e}")

# ---------------- EMPLOYEE FORM ----------------
def employee_form(window):
    global employee_treeview
    create_employee_table()  # Ensure table exists

    frame = Frame(window, width=1150, height=680, bg="white")
    frame.place(x=200, y=91)
    Label(frame, text="Manage Employee Details", font=("Times New Roman", 16, "bold"),
          bg="#0f4d7d", fg="white").place(x=0, y=0, relwidth=1)

    # ---- TREEVIEW ----
    tree_frame = Frame(frame, bg="white")
    tree_frame.place(x=10, y=50, width=1125, height=300)

    x_scroll = Scrollbar(tree_frame, orient=HORIZONTAL)
    y_scroll = Scrollbar(tree_frame, orient=VERTICAL)
    x_scroll.pack(side=BOTTOM, fill=X)
    y_scroll.pack(side=RIGHT, fill=Y)

    columns = ('empid', 'name', 'email', 'gender', 'dob', 'contact',
               'employment_type', 'education', 'work_shift', 'address',
               'doj', 'salary', 'user_type')
    employee_treeview = ttk.Treeview(tree_frame, columns=columns, show='headings',
                                     xscrollcommand=x_scroll.set, yscrollcommand=y_scroll.set)
    employee_treeview.pack(fill=BOTH, expand=True)
    x_scroll.config(command=employee_treeview.xview)
    y_scroll.config(command=employee_treeview.yview)

    for col in columns:
        employee_treeview.heading(col, text=col.upper())
        employee_treeview.column(col, width=100)
    load_employee_tree(employee_treeview)

    # ---- FORM ENTRIES ----
    entry_frame = Frame(frame, bg="white")
    entry_frame.place(x=10, y=360, width=1125, height=240)

    labels = ["Name","Email","Gender","DOB","Contact","Employment Type","Education","Work Shift",
              "Address","DOJ","Salary","User Type","Password"]
    entries_widgets = []

    for i, label in enumerate(labels):
        Label(entry_frame, text=label, font=("Times New Roman", 10, "bold"), bg="white").grid(row=i//4, column=(i%4)*2, padx=5, pady=5, sticky=W)
        if label in ["DOB","DOJ"]:
            entry = DateEntry(entry_frame, width=18, date_pattern='dd/mm/yyyy')
        elif label == "Gender":
            entry = ttk.Combobox(entry_frame, values=("MALE","FEMALE","OTHER"), state="readonly")
            entry.set("SELECT")
        elif label == "Employment Type":
            entry = ttk.Combobox(entry_frame, values=("Full Time","Part Time","Contract","Intern"), state="readonly")
            entry.set("SELECT")
        elif label == "Education":
            entry = ttk.Combobox(entry_frame, values=("10th","12th","Graduate","Under-graduate","post-graduate"), state="readonly")
            entry.set("SELECT")
        elif label == "Work Shift":
            entry = ttk.Combobox(entry_frame, values=("Morning","Afternoon","Evening","Night"), state="readonly")
            entry.set("SELECT")
        elif label == "User Type":
            entry = ttk.Combobox(entry_frame, values=("Employee","Admin"), state="readonly")
            entry.set("SELECT")
        elif label == "Address":
            entry = Text(entry_frame, width=20, height=2)
        else:
            entry = Entry(entry_frame)
        entry.grid(row=i//4, column=(i%4)*2+1, padx=5, pady=5, sticky=W)
        entries_widgets.append(entry)

    # ---- BUTTONS ----
    Button(frame, text="Add", bg="#0f4d7d", fg="white", width=12,
           command=lambda: add_employee(entries_widgets)).place(x=350, y=610)
    Button(frame, text="Update", bg="#0f4d7d", fg="white", width=12,
           command=lambda: update_employee(entries_widgets, employee_treeview)).place(x=470, y=610)
    Button(frame, text="Delete", bg="#0f4d7d", fg="white", width=12,
           command=lambda: delete_employee(employee_treeview)).place(x=590, y=610)
    Button(frame, text="Clear", bg="#0f4d7d", fg="white", width=12,
           command=lambda: clear_form(entries_widgets)).place(x=710, y=610)
    Button(frame, text="Download", bg="#0f4d7d", fg="white", width=12,
           command=download_employee_data).place(x=830, y=610)

    return frame
