# reports.py
import tkinter as tk
from tkinter import messagebox
from openpyxl import Workbook
import os
from db_helper import db_execute

def create_reports_tab(tab):
    tk.Label(tab, text="Reports & Export", font=("Arial", 14, "bold"), bg="#f4f6f7").pack(pady=20)
    tk.Button(tab, text="Export Products to Excel", font=("Arial",12,"bold"), bg="#2980b9", fg="white",
              command=export_to_excel).pack(pady=10)

def export_to_excel():
    rows = db_execute("SELECT * FROM products", fetch=True)
    if not rows:
        messagebox.showwarning("No Data", "No products to export")
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(["ID","Name","Quantity","Price","Category","Supplier"])
    for r in rows:
        ws.append(r)
    file_name = "inventory_report.xlsx"
    wb.save(file_name)
    messagebox.showinfo("Exported", f"Report saved as {file_name}")
    try:
        os.startfile(file_name)
    except:
        pass
