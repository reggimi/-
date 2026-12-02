import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class TechStoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ТехноМаркет - Магазин Электроники")
        self.root.geometry("950x700")
        self.root.minsize(600, 400)
        
        # Настройки цветов для тем
        self.themes = {
            "light": {
                "bg": "#ffffff", "fg": "#000000", "card_bg": "#f8f9fa", 
                "border": "#dee2e6", "accent": "#0d6efd", "price": "#198754",
                "input_bg": "#ffffff", "input_fg": "#000000", "placeholder": "#e9ecef"
            },
            "dark": {
                "bg": "#1e1e1e", "fg": "#e0e0e0", "card_bg": "#2d2d2d", 
                "border": "#404040", "accent": "#4dabf7", "price": "#69db7c",
                "input_bg": "#3c3c3c", "input_fg": "#ffffff", "placeholder": "#495057"
            }
        }
        
        self.config = self.load_config()
        self.orders = self.load_orders()
        self.cart = []
        
        # Товары без картинок
        self.products = [
            {"id": 1, "name": "Ноутбук ASUS VivoBook", "price": 45000, "category": "Ноутбуки"},
            {"id": 2, "name": "Наушники Sony WH-1000XM4", "price": 25000, "category": "Аудио"},
            {"id": 3, "name": "Мышь Logitech MX Master 3", "price": 8500, "category": "Периферия"},
            {"id": 4, "name": "Клавиатура Keychron K2", "price": 12000, "category": "Периферия"},
            {"id": 5, "name": "Монитор Dell UltraSharp 27\"", "price": 35000, "category": "Мониторы"},
            {"id": 6, "name": "Смартфон iPhone 15", "price": 85000, "category": "Смартфоны"},
        ]
        
        self.apply_theme(self.config.get("theme", "light"))
        self.create_widgets()
        self.root.bind("<Configure>", lambda e: self.render_products() if e.widget == self.root else None)
        self.render_products()

    # --- Файловая система ---
    def load_config(self):
        try:
            with open("config.json", "r", encoding="utf-8") as f: return json.load(f)
        except: return {"theme": "light"}

    def save_config(self):
        with open("config.json", "w", encoding="utf-8") as f: json.dump(self.config, f, ensure_ascii=False, indent=2)

    def load_orders(self):
        try:
            with open("orders.json", "r", encoding="utf-8") as f: return json.load(f)
        except: return []

    def save_orders(self):
        with open("orders.json", "w", encoding="utf-8") as f: json.dump(self.orders, f, ensure_ascii=False, indent=2)

    # --- Тема оформления ---
    def apply_theme(self, theme_name):
        self.current_theme = self.themes[theme_name]
        self.config["theme"] = theme_name
        self.save_config()
        
        style = ttk.Style()
        t = self.current_theme
        
        style.theme_use("clam")
        style.configure(".", background=t["bg"], foreground=t["fg"], fieldbackground=t["input_bg"])
        style.configure("TFrame", background=t["bg"])
        style.configure("TLabel", background=t["bg"], foreground=t["fg"])
        style.configure("Treeview", background=t["card_bg"], foreground=t["fg"], fieldbackground=t["card_bg"], rowheight=30)
        style.map("Treeview", background=[('selected', t["accent"])], foreground=[('selected', 'white')])
        
        style.configure("TButton", background=t["accent"], foreground="white", borderwidth=0, focusthickness=0, focuscolor='none')
        style.map("TButton", background=[('active', '#0b5ed7' if theme_name=='light' else '#3a8bd6')])
        
        style.configure("TEntry", fieldbackground=t["input_bg"], foreground=t["input_fg"], insertcolor=t["input_fg"])
        style.map("TEntry", fieldbackground=[('readonly', t["card_bg"])])
        
        style.configure("TNotebook", background=t["bg"])
        style.configure("TNotebook.Tab", background=t["card_bg"], foreground=t["fg"], padding=[15, 5])
        style.map("TNotebook.Tab", background=[("selected", t["accent"])], foreground=[("selected", "white")])
        
        style.configure("TLabelframe", background=t["bg"], foreground=t["fg"])
        style.configure("TLabelframe.Label", background=t["bg"], foreground=t["fg"])

        self.root.configure(bg=t["bg"])
        if hasattr(self, 'canvas'):
            self.canvas.configure(bg=t["bg"])

    def toggle_theme(self):
        new_theme = "dark" if self.config["theme"] == "light" else "light"
        self.apply_theme(new_theme)
        self.render_products()
        self.update_history_view()

    # --- Интерфейс ---
    def create_widgets(self):
        header = ttk.Frame(self.root)
        header.pack(fill=tk.X, padx=15, pady=10)
        
        ttk.Label(header, text="🛒 ТехноМаркет", font=("Segoe UI", 18, "bold")).pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_products())
        search_entry = ttk.Entry(header, textvariable=self.search_var, width=35)
        search_entry.pack(side=tk.LEFT, padx=20, ipady=5)
        
        theme_text = "🌙 Темная" if self.config["theme"]=="light" else "☀️ Светлая"
        self.theme_btn = ttk.Button(header, text=theme_text, command=self.toggle_theme)
        self.theme_btn.pack(side=tk.RIGHT, ipadx=10, ipady=5)
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        catalog_frame = ttk.Frame(self.notebook)
        self.notebook.add(catalog_frame, text="Каталог товаров")
        
        self.canvas = tk.Canvas(catalog_frame, bg=self.current_theme["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(catalog_frame, orient="vertical", command=self.canvas.yview)
        self.products_frame = ttk.Frame(self.canvas)
        
        self.products_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.products_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig("all", width=e.width))
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        cart_footer = ttk.Frame(catalog_frame)
        cart_footer.pack(fill=tk.X, pady=15)
        self.cart_btn = ttk.Button(cart_footer, text=f"🛒 Корзина (0 шт.) | 0 ₽", command=self.open_cart)
        self.cart_btn.pack(side=tk.RIGHT, ipadx=15, ipady=8)
        
        history_frame = ttk.Frame(self.notebook)
        self.notebook.add(history_frame, text="История заказов")
        
        columns = ("date", "total", "items_count")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=20)
        self.history_tree.heading("date", text="Дата заказа")
        self.history_tree.heading("total", text="Сумма")
        self.history_tree.heading("items_count", text="Товаров")
        
        for col in columns:
            self.history_tree.column(col, anchor=tk.CENTER)
        self.history_tree.column("date", width=200)
        self.history_tree.column("total", width=150)
        self.history_tree.column("items_count", width=100)
            
        self.history_tree.pack(fill=tk.BOTH, expand=True)
        self.update_history_view()

    # --- ОТРИСОВКА КАТАЛОГА (БЕЗ КАРТИНОК) ---
    def render_products(self, products=None):
        for widget in self.products_frame.winfo_children():
            widget.destroy()
            
        display_products = products if products is not None else self.products
        
        if not display_products:
            ttk.Label(self.products_frame, text="Товары не найдены 😔", font=("Segoe UI", 14)).pack(pady=100)
            return
            
        canvas_width = max(self.canvas.winfo_width(), 600)
        min_card_width = 280
        cols = max(1, canvas_width // min_card_width)
        
        for c in range(cols):
            self.products_frame.columnconfigure(c, weight=1, minsize=min_card_width)

        card_w = int(canvas_width / cols) - 20
        placeholder_h = 150 # Фиксированная высота заглушки

        for i, prod in enumerate(display_products):
            row, col = divmod(i, cols)
            
            card = tk.Frame(self.products_frame, bd=1, relief="solid", 
                            bg=self.current_theme["card_bg"], 
                            highlightbackground=self.current_theme["border"],
                            padx=15, pady=15)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            # Красивая цветная заглушка вместо фото
            placeholder = tk.Label(card, text=prod["category"], 
                                   bg=self.current_theme["placeholder"],
                                   fg=self.current_theme["fg"],
                                   font=("Segoe UI", 14, "bold"),
                                   height=6, # Высота в строках текста
                                   relief="flat")
            placeholder.pack(fill=tk.X, pady=(0, 15))
            
            ttk.Label(card, text=prod["name"], font=("Segoe UI", 12, "bold"), wraplength=card_w-30).pack(anchor="w")
            ttk.Label(card, text=prod["category"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 10))
            
            price_lbl = tk.Label(card, text=f"{prod['price']:,} ₽", fg=self.current_theme["price"], 
                                 bg=self.current_theme["card_bg"], font=("Segoe UI", 16, "bold"))
            price_lbl.pack(anchor="w", pady=(0, 15))
            
            btn = ttk.Button(card, text="➕ В корзину", command=lambda p=prod: self.add_to_cart(p))
            btn.pack(fill=tk.X, side=tk.BOTTOM, ipady=5)

    def filter_products(self):
        query = self.search_var.get().lower()
        filtered = [p for p in self.products if query in p["name"].lower() or query in p["category"].lower()]
        self.render_products(filtered)

    # --- КОРЗИНА И ОФОРМЛЕНИЕ ---
    def add_to_cart(self, product):
        existing = next((item for item in self.cart if item["id"] == product["id"]), None)
        if existing:
            existing["qty"] += 1
        else:
            self.cart.append({**product, "qty": 1})
        self.update_cart_button()
        messagebox.showinfo("Успех", f"«{product['name']}» добавлен в корзину!")

    def update_cart_button(self):
        total_qty = sum(i['qty'] for i in self.cart)
        total_price = sum(i['price'] * i['qty'] for i in self.cart)
        self.cart_btn.config(text=f"🛒 Корзина ({total_qty} шт.) | {total_price:,} ₽")

    def open_cart(self):
        if not self.cart:
            messagebox.showwarning("Пусто", "Ваша корзина пуста!")
            return

        win = tk.Toplevel(self.root)
        win.title("Оформление заказа")
        win.geometry("550x650")
        win.resizable(False, False)
        
        style = ttk.Style()
        t = self.current_theme
        style.configure("Cart.TFrame", background=t["bg"])
        win.configure(bg=t["bg"])
        
        frame = ttk.Frame(win, style="Cart.TFrame", padding=25)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Ваши товары:", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        
        list_frame = ttk.Frame(frame, style="Cart.TFrame")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        total = 0
        for i, item in enumerate(self.cart):
            row = ttk.Frame(list_frame, style="Cart.TFrame")
            row.pack(fill=tk.X, pady=5)
            
            ttk.Label(row, text=item["name"], width=25, anchor="w").pack(side=tk.LEFT)
            
            qty_frame = ttk.Frame(row, style="Cart.TFrame")
            qty_frame.pack(side=tk.LEFT, padx=10)
            ttk.Button(qty_frame, text="-", width=2, command=lambda idx=i, w=win: self.change_qty(idx, -1, w)).pack(side=tk.LEFT)
            ttk.Label(qty_frame, text=str(item["qty"]), width=3).pack(side=tk.LEFT)
            ttk.Button(qty_frame, text="+", width=2, command=lambda idx=i, w=win: self.change_qty(idx, 1, w)).pack(side=tk.LEFT)
            
            item_total = item["price"] * item["qty"]
            total += item_total
            ttk.Label(row, text=f"{item_total:,} ₽", width=12, anchor="e").pack(side=tk.RIGHT)
            
            ttk.Button(row, text="❌", width=2, command=lambda idx=i, w=win: self.remove_from_cart(idx, w)).pack(side=tk.RIGHT, padx=5)
            
        ttk.Separator(frame, orient="horizontal").pack(fill=tk.X, pady=15)
        ttk.Label(frame, text=f"ИТОГО К ОПЛАТЕ: {total:,} ₽", font=("Segoe UI", 16, "bold"), foreground=t["price"]).pack(anchor="e")
        
        form_frame = ttk.LabelFrame(frame, text="Данные для доставки", padding=15)
        form_frame.pack(fill=tk.X, pady=15)
        
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.address_var = tk.StringVar()
        
        ttk.Entry(form_frame, textvariable=self.name_var, width=45).pack(fill=tk.X, pady=5)
        ttk.Entry(form_frame, textvariable=self.phone_var, width=45).pack(fill=tk.X, pady=5)
        ttk.Entry(form_frame, textvariable=self.address_var, width=45).pack(fill=tk.X, pady=5)
        
        checkout_btn = ttk.Button(frame, text="✅ Оформить заказ", command=lambda: self.checkout(total, win))
        checkout_btn.pack(fill=tk.X, pady=10, ipady=8)

    def change_qty(self, index, delta, window):
        self.cart[index]["qty"] += delta
        if self.cart[index]["qty"] <= 0: self.cart.pop(index)
        self.update_cart_button()
        window.destroy()
        self.open_cart()

    def remove_from_cart(self, index, window):
        self.cart.pop(index)
        self.update_cart_button()
        window.destroy()
        self.open_cart()

    def checkout(self, total, window):
        name, phone, address = self.name_var.get(), self.phone_var.get(), self.address_var.get()
        if not all([name, phone, address]):
            messagebox.showerror("Ошибка", "Заполните все поля доставки!")
            return
            
        order = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "customer": name, "phone": phone, "address": address,
            "total": total, "items": len(self.cart)
        }
        self.orders.append(order)
        self.save_orders()
        self.cart = []
        self.update_cart_button()
        self.update_history_view()
        window.destroy()
        messagebox.showinfo("Заказ принят!", f"Спасибо, {name}! Заказ на {total:,} ₽ оформлен.")

    def update_history_view(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        for i, order in enumerate(reversed(self.orders)):
            tag = 'oddrow' if i % 2 == 0 else 'evenrow'
            self.history_tree.insert("", tk.END, values=(order["date"], f"{order['total']:,} ₽", order["items"]), tags=(tag,))

if __name__ == "__main__":
    root = tk.Tk()
    app = TechStoreApp(root)
    root.mainloop()