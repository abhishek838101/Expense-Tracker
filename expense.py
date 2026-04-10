# Personal Expense Tracker with Enhanced GUI and Delete Feature

import sqlite3
from tkinter import Tk, Label, Entry, Button, messagebox, Frame
from tkinter.ttk import Treeview, Style
import matplotlib.pyplot as plt
import pandas as pd

# Database Setup
def setup_database():
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL UNIQUE,
                        password TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        amount REAL,
                        category TEXT,
                        type TEXT,
                        date TEXT,
                        FOREIGN KEY(user_id) REFERENCES users(id))''')
    connection.commit()
    connection.close()

# User Authentication
def register_user(username, password):
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    try:
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        connection.commit()
        messagebox.showinfo('Success', 'User registered successfully!')
    except sqlite3.IntegrityError:
        messagebox.showerror('Error', 'Username already exists.')
    finally:
        connection.close()

def login_user(username, password):
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    cursor.execute('SELECT id FROM users WHERE username = ? AND password = ?', (username, password))
    user = cursor.fetchone()
    connection.close()
    if user:
        return user[0]
    else:
        messagebox.showerror('Error', 'Invalid username or password.')
        return None

# Transaction Management
def add_transaction(user_id, amount, category, t_type, date):
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    cursor.execute('''INSERT INTO transactions (user_id, amount, category, type, date)
                      VALUES (?, ?, ?, ?, ?)''', (user_id, amount, category, t_type, date))
    connection.commit()
    connection.close()
    messagebox.showinfo('Success', 'Transaction added successfully!')

def view_transactions(user_id):
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    cursor.execute('SELECT id, amount, category, type, date FROM transactions WHERE user_id = ?', (user_id,))
    transactions = cursor.fetchall()
    connection.close()
    return transactions

def delete_transaction(transaction_id):
    connection = sqlite3.connect('expense_tracker.db')
    cursor = connection.cursor()
    cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
    connection.commit()
    connection.close()
    messagebox.showinfo('Success', 'Transaction deleted successfully!')

# Data Visualization
def visualize_expenses(user_id):
    transactions = view_transactions(user_id)
    df = pd.DataFrame(transactions, columns=['ID', 'Amount', 'Category', 'Type', 'Date'])
    if df.empty:
        messagebox.showinfo('No Data', 'No transactions to visualize.')
        return

    expense_data = df[df['Type'] == 'Expense']
    if not expense_data.empty:
        category_totals = expense_data.groupby('Category')['Amount'].sum()
        category_totals.plot.pie(autopct='%1.1f%%', startangle=90)
        plt.title('Expenses by Category')
        plt.ylabel('')
        plt.show()
    else:
        messagebox.showinfo('No Data', 'No expenses recorded.')

# GUI Implementation
# GUI Implementation
def main_gui():
    setup_database()

    def register():
        register_user(username.get(), password.get())

    def login():
        user_id = login_user(username.get(), password.get())
        if user_id:
            root.withdraw()  # Hide the login window
            open_dashboard(user_id)  # Open the dashboard

    def open_dashboard(user_id):
        dashboard = Tk()
        dashboard.title('Expense Tracker Dashboard')
        dashboard.geometry('800x600')
        dashboard.configure(bg='#f5f5f5')

        style = Style()
        style.configure('Treeview', rowheight=25, font=('Arial', 10))
        style.configure('Treeview.Heading', font=('Arial', 12, 'bold'))

        def add():
            add_transaction(user_id, float(amount.get()), category.get(), t_type.get(), date.get())
            update_table()

        def delete():
            selected_item = table.selection()
            if not selected_item:
                messagebox.showerror('Error', 'Please select a transaction to delete.')
                return

            transaction_id = table.item(selected_item)['values'][0]
            delete_transaction(transaction_id)
            update_table()

        def update_table():
            for row in table.get_children():
                table.delete(row)
            transactions = view_transactions(user_id)
            for t in transactions:
                table.insert('', 'end', values=t)

        def visualize():
            visualize_expenses(user_id)

        frame = Frame(dashboard, bg='#ffffff', padx=10, pady=10)
        frame.pack(pady=10)

        Label(frame, text='Amount', font=('Arial', 12), bg='#ffffff').grid(row=0, column=0, padx=5, pady=5)
        amount = Entry(frame, font=('Arial', 12))
        amount.grid(row=0, column=1, padx=5, pady=5)

        Label(frame, text='Category', font=('Arial', 12), bg='#ffffff').grid(row=1, column=0, padx=5, pady=5)
        category = Entry(frame, font=('Arial', 12))
        category.grid(row=1, column=1, padx=5, pady=5)

        Label(frame, text='Type (Income/Expense)', font=('Arial', 12), bg='#ffffff').grid(row=2, column=0, padx=5, pady=5)
        t_type = Entry(frame, font=('Arial', 12))
        t_type.grid(row=2, column=1, padx=5, pady=5)

        Label(frame, text='Date (YYYY-MM-DD)', font=('Arial', 12), bg='#ffffff').grid(row=3, column=0, padx=5, pady=5)
        date = Entry(frame, font=('Arial', 12))
        date.grid(row=3, column=1, padx=5, pady=5)

        Button(frame, text='Add Transaction', command=add, font=('Arial', 12), bg='#4caf50', fg='#ffffff').grid(row=4, column=0, columnspan=2, pady=10)

        table_frame = Frame(dashboard, bg='#f0f0f0')
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)

        table = Treeview(table_frame, columns=('ID', 'Amount', 'Category', 'Type', 'Date'), show='headings')
        table.heading('ID', text='ID')
        table.heading('Amount', text='Amount')
        table.heading('Category', text='Category')
        table.heading('Type', text='Type')
        table.heading('Date', text='Date')
        table.column('ID', width=50)
        table.pack(fill='both', expand=True)

        Button(dashboard, text='Delete Transaction', command=delete, font=('Arial', 12), bg='#f44336', fg='#ffffff').pack(pady=5)
        Button(dashboard, text='Visualize Expenses', command=visualize, font=('Arial', 12), bg='#2196f3', fg='#ffffff').pack(pady=5)

        update_table()

    root = Tk()
    root.title('Expense Tracker')
    root.geometry('400x300')
    root.configure(bg='#e0f7fa')

    Label(root, text='Username', font=('Arial', 12), bg='#e0f7fa').grid(row=0, column=0, padx=10, pady=10)
    username = Entry(root, font=('Arial', 12))
    username.grid(row=0, column=1, padx=10, pady=10)

    Label(root, text='Password', font=('Arial', 12), bg='#e0f7fa').grid(row=1, column=0, padx=10, pady=10)
    password = Entry(root, show='*', font=('Arial', 12))
    password.grid(row=1, column=1, padx=10, pady=10)

    Button(root, text='Register', command=register, font=('Arial', 12), bg='#4caf50', fg='#ffffff').grid(row=2, column=0, padx=10, pady=20)
    Button(root, text='Login', command=login, font=('Arial', 12), bg='#2196f3', fg='#ffffff').grid(row=2, column=1, padx=10, pady=20)

    root.mainloop()


if __name__ == '__main__':
    main_gui()
