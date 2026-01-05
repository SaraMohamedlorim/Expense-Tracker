"""
Imports the modern GUI library CustomTkinter and assigns it the alias ctk for creating attractive and modern interface elements.

import sqlite3
Used to interact with the built-in SQLite database in Python.

import csv
Enables exporting data to CSV files.

from tkinter import messagebox, filedialog, ttk
messagebox: Displays alert, confirmation, and error dialogs.
filedialog: Opens a save file dialog when exporting CSV files.

ttk: Provides advanced widgets such as Treeview for displaying tables.

from datetime import datetime
Used to get the current date (e.g., YYYY-MM-DD) when adding a new expense.

import matplotlib.pyplot as plt
Used for plotting visualizations, such as a pie chart, when the user clicks the "Chart" button.

DB_NAME = "expenses.db"
A constant that defines the name of the SQLite database file used to store all expenses.


"""

import customtkinter as ctk
import sqlite3
import csv
from tkinter import messagebox, filedialog, ttk
from datetime import datetime
import matplotlib.pyplot as plt

DB_NAME = "expenses.db"

"""            DATABASE      """
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def fetch_expenses(order_by="date"):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM expenses ORDER BY {order_by}")
    rows = cur.fetchall()
    conn.close()
    return rows

def add_expense(title, amount, category):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO expenses (title, amount, category, date) VALUES (?, ?, ?, ?)",
                (title, amount, category, datetime.now().strftime("%Y-%m-%d")))
    conn.commit()
    conn.close()

def delete_expense(expense_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()

def update_expense(expense_id, title, amount, category):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE expenses SET title=?, amount=?, category=? WHERE id=?",
                (title, amount, category, expense_id))
    conn.commit()
    conn.close()

"""                  GUI               """
"""

class ExpenseTracker(ctk.CTk):
The main class for the application window, inheriting from CTk.

super().__init__()
Initializes the parent CTk window.

self.title(...)
Sets the window title.

self.geometry("850x600")
Defines the initial size of the window.

self.configure(padx=10, pady=10)
Adds internal padding around the window's content.

self.budget = ctk.DoubleVar(value=0)
A variable to store the user's budget (can be linked to widgets).

self.total_expenses = 0
A local variable that keeps track of the total calculated expenses.

self.create_widgets()
Calls the method that creates all the widgets (buttons, inputs, table, etc.).

self.refresh_table()
Loads and displays data in the table immediately when the app starts.

"""
class ExpenseTracker(ctk.CTk):
    # ستدعي مُهيِّئ الفئة الأصلية (CTk) لتهيئة النافذة الأساسية (إنه يجهّز كل شيء الداخلي الذي يحتاجه CTk قبل أن نضيف عناصرنا).
    def __init__(self):
        super().__init__()
        self.title("💰 Expense Tracker")
        self.geometry("850x600")
        self.configure(padx=10, pady=10)

        self.budget = ctk.DoubleVar(value=0)
        self.total_expenses = 0

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        """           ENTER EXPENSE DATA     """
        input_frame = ctk.CTkFrame(self) 
        input_frame.pack(pady=10, fill="x")

        self.title_entry = ctk.CTkEntry(input_frame, placeholder_text="Title")
        self.title_entry.grid(row=0, column=0, padx=5, pady=5)

        self.amount_entry = ctk.CTkEntry(input_frame, placeholder_text="Amount")
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        self.category_entry = ctk.CTkEntry(input_frame, placeholder_text="Category")
        self.category_entry.grid(row=0, column=2, padx=5, pady=5)

        add_btn = ctk.CTkButton(input_frame, text="➕ Add", command=self.add_expense_action)
        add_btn.grid(row=0, column=3, padx=5)

        """          EXPENSE DISPLAY TABLE        """
        self.tree = ttk.Treeview(self, columns=("ID", "Title", "Amount", "Category", "Date"), show="headings")
        for col in ("ID", "Title", "Amount", "Category", "Date"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", stretch=True)
        self.tree.pack(pady=10, fill="both", expand=True)

        """      CONTROL BUTTONS     """
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(fill="x", pady=5)

        ctk.CTkButton(btn_frame, text="🗑 Delete", command=self.delete_selected).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="✏ Edit", command=self.edit_selected).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="📊 Chart", command=self.show_chart).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="💾 Export CSV", command=self.export_csv).pack(side="left", padx=5)

        """            BUDGET FIELD         """
        budget_frame = ctk.CTkFrame(self)
        budget_frame.pack(fill="x", pady=10)
        ctk.CTkLabel(budget_frame, text="Set Monthly Budget:").pack(side="left", padx=5)
        self.budget_entry = ctk.CTkEntry(budget_frame, width=80)
        self.budget_entry.pack(side="left", padx=5)
        ctk.CTkButton(budget_frame, text="Apply", command=self.set_budget).pack(side="left", padx=5)
        self.budget_label = ctk.CTkLabel(budget_frame, text="Budget: $0")
        self.budget_label.pack(side="right", padx=5)
    # يربط بين قاعدة البيانات والواجهة الرسومية.
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        rows = fetch_expenses()

        """
        ] هو العمود الثالث في كل صف (مبلغ المصروف).

        نأخذ كل مبالغ المصروفات ونحسب مجموعها باستخدام sum.

        نخزن النتيجة في self.total_expenses لكي نستخدمها لاحقًا (مثلاً لحساب الفرق مع الميزانية).
        """
        self.total_expenses = sum([r[2] for r in rows])
        # لقة تمر على كل صف تم جلبه من قاعدة البيانات.

        # self.tree.insert("", "end", values=r):
       
    #    تضيف الصف إلى الجدول.

    #   "" يعني ليس له أب (لأننا نعرضه كصف رئيسي وليس كفرع).

    #  "end" تعني أضفه في آخر الجدول.

    #  values=r تعني ضع القيم الخاصة بهذا الصف في الأعمدة (ID, Title, Amount, Category, Date).
        for r in rows:
            self.tree.insert("", "end", values=r)

        """
        ي النهاية تستدعي دالة update_budget_status()، وهي دالة أخرى في الكلاس مسؤولة عن تحديث النص الموجود بجانب الميزانية.

        غالبًا تقوم بحساب الفرق بين الميزانية (self.budget) والمجموع الكلي للمصروفات (self.total_expenses)،
       ثم تغيّر لون النص أو تعرض تحذير إذا تجاوزت الميزانية.
        """
        self.update_budget_status()

    def add_expense_action(self):
        title = self.title_entry.get().strip()
        amount = self.amount_entry.get().strip()
        category = self.category_entry.get().strip()

        if not title or not amount or not category:
            messagebox.showerror("Error", "All fields are required!")
            return
        try:
            amount = float(amount)
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number!")
            return

        add_expense(title, amount, category)
        self.refresh_table()
        self.title_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.category_entry.delete(0, "end")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to delete.")
            return
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete?")
        if confirm:
            expense_id = self.tree.item(selected[0])['values'][0]
            delete_expense(expense_id)
            self.refresh_table()

    def edit_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to edit.")
            return
        item = self.tree.item(selected[0])['values']
        EditWindow(self, item, self.refresh_table)

    def set_budget(self):
        try:
            self.budget.set(float(self.budget_entry.get()))
        except ValueError:
            messagebox.showerror("Error", "Budget must be a number!")
        self.update_budget_status()

    def update_budget_status(self):
        if self.budget.get() > 0:
            percent = (self.total_expenses / self.budget.get()) * 100
            self.budget_label.configure(text=f"Budget: ${self.budget.get()} | Used: {percent:.1f}%")
            if percent > 100:
                self.budget_label.configure(text_color="red")
            else:
                self.budget_label.configure(text_color="green")

    def export_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if filename:
            rows = fetch_expenses()
            with open(filename, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Title", "Amount", "Category", "Date"])
                writer.writerows(rows)
            messagebox.showinfo("Success", "Data exported successfully!")

    def show_chart(self):
        rows = fetch_expenses()
        categories = {}
        for r in rows:
            categories[r[3]] = categories.get(r[3], 0) + r[2]
        plt.pie(categories.values(), labels=categories.keys(), autopct='%1.1f%%')
        plt.title("Expenses by Category")
        plt.show()

"""EXPENSE ADJUSTMENT WINDOW"""
class EditWindow(ctk.CTkToplevel):
    def __init__(self, parent, item, refresh_callback):
        super().__init__(parent)
        self.title("Edit Expense")
        self.geometry("300x200")
        self.item_id = item[0]
        self.refresh_callback = refresh_callback

        ctk.CTkLabel(self, text="Title").pack(pady=5)
        self.title_entry = ctk.CTkEntry(self)
        self.title_entry.insert(0, item[1])
        self.title_entry.pack()

        ctk.CTkLabel(self, text="Amount").pack(pady=5)
        self.amount_entry = ctk.CTkEntry(self)
        self.amount_entry.insert(0, item[2])
        self.amount_entry.pack()

        ctk.CTkLabel(self, text="Category").pack(pady=5)
        self.category_entry = ctk.CTkEntry(self)
        self.category_entry.insert(0, item[3])
        self.category_entry.pack()

        ctk.CTkButton(self, text="Save", command=self.save).pack(pady=10)

    def save(self):
        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Amount must be a number!")
            return
        update_expense(self.item_id, self.title_entry.get(), amount, self.category_entry.get())
        self.refresh_callback()
        self.destroy() 

"""       RUN THE PROGRAM         """
if __name__ == "__main__":
    init_db()
    app = ExpenseTracker()
    app.mainloop()
   