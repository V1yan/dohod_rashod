import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class SimpleFinanceApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Доходы и Расходы")
        self.root.geometry("900x600")
        
        self.setup_db()
        self.create_ui()
        self.load_data()
        
    def setup_db(self):
        """Упрощенная настройка базы данных"""
        self.conn = sqlite3.connect('finance_simple.db')
        self.cursor = self.conn.cursor()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY,
                date TEXT,
                type TEXT,
                category TEXT,
                amount REAL,
                description TEXT
            )
        ''')
        self.conn.commit()

    def create_ui(self):
        """Создание упрощенного интерфейса"""
        # Основные фреймы
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для адаптивности
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Форма добавления операции
        input_frame = ttk.LabelFrame(main_frame, text="Новая операция", padding="5")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Поля ввода в одну строку
        row1 = ttk.Frame(input_frame)
        row1.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Label(row1, text="Тип:").pack(side=tk.LEFT, padx=2)
        self.type_var = tk.StringVar(value="Расход")
        type_combo = ttk.Combobox(row1, textvariable=self.type_var, 
                                 values=["Доход", "Расход"], width=8, state="readonly")
        type_combo.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(row1, text="Категория:").pack(side=tk.LEFT, padx=2)
        self.cat_var = tk.StringVar()
        self.cat_combo = ttk.Combobox(row1, textvariable=self.cat_var, width=12)
        self.cat_combo.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(row1, text="Сумма:").pack(side=tk.LEFT, padx=2)
        self.amount_entry = ttk.Entry(row1, width=10)
        self.amount_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Label(row1, text="Описание:").pack(side=tk.LEFT, padx=2)
        self.desc_entry = ttk.Entry(row1, width=15)
        self.desc_entry.pack(side=tk.LEFT, padx=2)
        
        ttk.Button(row1, text="Добавить", command=self.add_transaction).pack(side=tk.LEFT, padx=5)
        
        # Блок баланса
        stats_frame = ttk.LabelFrame(main_frame, text="Баланс", padding="5")
        stats_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.balance_label = ttk.Label(stats_frame, text="0.00 ₽", font=("Arial", 16, "bold"))
        self.balance_label.pack()
        
        # График
        chart_frame = ttk.LabelFrame(main_frame, text="Аналитика", padding="5")
        chart_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(0, weight=1)
        
        self.chart_canvas = None
        self.setup_chart(chart_frame)
        
        # История операций
        history_frame = ttk.LabelFrame(main_frame, text="История операций", padding="5")
        history_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # Таблица
        columns = ("Дата", "Тип", "Категория", "Сумма", "Описание")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=8)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопки управления
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=5)
        
        ttk.Button(button_frame, text="Обновить график", 
                  command=self.update_chart).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Удалить операцию", 
                  command=self.delete_transaction).pack(side=tk.LEFT, padx=2)
        ttk.Button(button_frame, text="Очистить все", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=2)

    def setup_chart(self, parent):
        """Настройка графика"""
        fig = Figure(figsize=(5, 3), dpi=100)
        self.ax = fig.add_subplot(111)
        self.chart_canvas = FigureCanvasTkAgg(fig, parent)
        self.chart_canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    def load_data(self):
        """Загрузка данных"""
        self.update_categories()
        self.refresh_transactions()
        self.update_balance()
        self.update_chart()

    def update_categories(self):
        """Обновление списка категорий"""
        categories = ["Зарплата", "Еда", "Транспорт", "Развлечения", "Жилье", "Другое"]
        self.cat_combo['values'] = categories
        if categories:
            self.cat_combo.set(categories[0])

    def add_transaction(self):
        """Добавление новой операции"""
        try:
            amount = float(self.amount_entry.get())
            category = self.cat_var.get() or "Другое"
            description = self.desc_entry.get() or "Без описания"
            trans_type = "income" if self.type_var.get() == "Доход" else "expense"
            date = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
            
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительной")
                return
            
            self.cursor.execute('''
                INSERT INTO transactions (date, type, category, amount, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (date, trans_type, category, amount, description))
            
            self.conn.commit()
            
            # Очистка полей
            self.amount_entry.delete(0, tk.END)
            self.desc_entry.delete(0, tk.END)
            
            # Обновление данных
            self.load_data()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму")

    def refresh_transactions(self):
        """Обновление таблицы операций"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.cursor.execute('''
            SELECT date, type, category, amount, description 
            FROM transactions 
            ORDER BY date DESC
            LIMIT 100
        ''')
        
        for row in self.cursor.fetchall():
            amount_text = f"+{row[3]:.2f} ₽" if row[1] == 'income' else f"-{row[3]:.2f} ₽"
            type_text = "Доход" if row[1] == 'income' else "Расход"
            self.tree.insert("", tk.END, values=(row[0], type_text, row[2], amount_text, row[4]))

    def update_balance(self):
        """Обновление баланса"""
        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'income'")
        income = self.cursor.fetchone()[0] or 0
        
        self.cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'expense'")
        expense = self.cursor.fetchone()[0] or 0
        
        balance = income - expense
        color = "green" if balance >= 0 else "red"
        self.balance_label.config(text=f"{balance:.2f} ₽", foreground=color)

    def update_chart(self):
        """Обновление графика"""
        self.ax.clear()
        
        # Получаем данные для графика
        self.cursor.execute('''
            SELECT category, SUM(amount) 
            FROM transactions 
            WHERE type = 'expense' 
            GROUP BY category
        ''')
        expenses = self.cursor.fetchall()
        
        if expenses:
            categories = [row[0] for row in expenses]
            amounts = [row[1] for row in expenses]
            
            self.ax.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
            self.ax.set_title('Расходы по категориям')
        else:
            self.ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center', transform=self.ax.transAxes)
            self.ax.set_title('Добавьте операции для анализа')
        
        self.chart_canvas.draw()

    def delete_transaction(self):
        """Удаление выбранной операции"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите операцию для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Удалить выбранную операцию?"):
            item = self.tree.item(selection[0])
            values = item['values']
            
            # Находим и удаляем операцию
            self.cursor.execute('''
                DELETE FROM transactions 
                WHERE date = ? AND category = ? AND amount = ?
            ''', (values[0], values[2], float(values[3].replace('₽', '').replace('+', '').replace('-', ''))))
            
            self.conn.commit()
            self.load_data()

    def clear_all(self):
        """Очистка всех данных"""
        if messagebox.askyesno("Подтверждение", "Удалить ВСЕ операции? Это действие нельзя отменить!"):
            self.cursor.execute("DELETE FROM transactions")
            self.conn.commit()
            self.load_data()

    def __del__(self):
        """Закрытие соединения с БД"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = SimpleFinanceApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()