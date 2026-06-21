import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import simpledialog
from db import get_connection
from PIL import Image, ImageTk
import os
from PIL import Image, ImageTk
FONT = ("Times New Roman", 12)

BG_MAIN = "#FFFFFF"
BG_SECONDARY = "#7FFF00"
BG_ACCENT = "#00FA9A"
BG_DISCOUNT = "#2E8B57"


class LoginWindow:

    def __init__(self, root):

        self.root = root

        root.title("ООО Обувь - Авторизация")
        root.geometry("400x250")
        root.configure(bg=BG_MAIN)
        try:
            img = Image.open("images/Icon.png")
            self.icon = ImageTk.PhotoImage(img)
            root.iconphoto(True, self.icon)
        except Exception as e:
            print(e)
        tk.Label(
            root,
            text="Авторизация",
            font=("Times New Roman", 16, "bold"),
            bg=BG_MAIN
        ).pack(pady=15)
        try:

            logo_path = os.path.join(
                "images",
                "picture.png"
            )

            img = Image.open(logo_path)

            img.thumbnail((150, 150))

            self.logo = ImageTk.PhotoImage(img)

            tk.Label(
                root,
                image=self.logo,
                bg=BG_MAIN
            ).pack()

        except:
            pass
        tk.Label(
            root,
            text="Логин",
            font=FONT,
            bg=BG_MAIN
        ).pack()

        self.login_entry = tk.Entry(root, font=FONT)
        self.login_entry.pack()

        tk.Label(
            root,
            text="Пароль",
            font=FONT,
            bg=BG_MAIN
        ).pack(pady=(10, 0))

        self.password_entry = tk.Entry(
            root,
            show="*",
            font=FONT
        )
        self.password_entry.pack()

        tk.Button(
            root,
            text="Войти",
            bg=BG_ACCENT,
            font=FONT,
            command=self.login
        ).pack(pady=15)

        tk.Button(
            root,
            text="Войти как гость",
            bg=BG_SECONDARY,
            font=FONT,
            command=self.guest_login
        ).pack()

    def guest_login(self):

        self.root.destroy()

        root = tk.Tk()

        ProductsWindow(root, "Гость")

        root.mainloop()

    def login(self):

        login = self.login_entry.get()
        password = self.password_entry.get()

        try:

            conn = get_connection()

            cur = conn.cursor()

            cur.execute(
                """
                SELECT r.role_name
                FROM users u
                JOIN roles r
                    ON u.role_id = r.role_id
                WHERE u.login=%s
                AND u.password_hash=%s
                """,
                (login, password)
            )

            result = cur.fetchone()

            cur.close()
            conn.close()

            if result:

                role = result[0]

                self.root.destroy()

                root = tk.Tk()

                ProductsWindow(root, role)

                root.mainloop()

            else:

                messagebox.showerror(
                    "Ошибка",
                    "Неверный логин или пароль"
                )

        except Exception as e:

            messagebox.showerror(
                "Ошибка БД",
                str(e)
            )


class ProductsWindow:

    def __init__(self, root, role):

        self.root = root
        self.role = role

        root.title(f"Каталог товаров ({role})")
        root.geometry("1000x600")
        root.configure(bg=BG_MAIN)
        try:
            img = Image.open("images/Icon.png")
            self.icon = ImageTk.PhotoImage(img)
            root.iconphoto(True, self.icon)
        except Exception as e:
            print(e)
        tk.Label(
            root,
            text=f"Каталог товаров | Роль: {role}",
            bg=BG_MAIN,
            font=("Times New Roman", 16, "bold")
        ).pack(pady=10)

        # Поиск для менеджера и администратора
        if role in ("Менеджер", "Администратор"):

            search_frame = tk.Frame(root, bg=BG_SECONDARY)
            search_frame.pack(fill="x", padx=10)

            self.search_entry = tk.Entry(
                search_frame,
                font=FONT
            )
            self.search_entry.pack(
                side="left",
                padx=5,
                pady=5
            )
            tk.Button(
                search_frame,
                text="Показать все",
                bg=BG_ACCENT,
                font=FONT,
                command=self.refresh_products
            ).pack(side="left", padx=5)
            self.filter_var = tk.StringVar()
            self.filter_var.set("Все")

            filter_box = ttk.Combobox(
                search_frame,
                textvariable=self.filter_var,
                values=[
                    "Все",
                    "Со скидкой >15%",
                    "Есть на складе"
                ],
                width=20
            )

            filter_box.pack(side="left", padx=5)
            # Фильтр
            self.filter_var = tk.StringVar()
            self.filter_var.set("Все")

            ttk.Combobox(
                search_frame,
                textvariable=self.filter_var,
                values=[
                    "Все",
                    "Со скидкой >15%",
                    "Есть на складе"
                ],
                width=20
            ).pack(side="left", padx=5)
            tk.Button(
                search_frame,
                text="Фильтр",
                bg=BG_ACCENT,
                command=self.apply_filter
            ).pack(side="left", padx=5)
            # Сортировка
            self.sort_var = tk.StringVar()
            self.sort_var.set("Название")

            ttk.Combobox(
                search_frame,
                textvariable=self.sort_var,
                values=[
                    "Название",
                    "Цена ↑",
                    "Цена ↓"
                ],
                width=15
            ).pack(side="left", padx=5)
            tk.Button(
                search_frame,
                text="Поиск",
                bg=BG_ACCENT,
                font=FONT,
                command=self.search_products
            ).pack(side="left", padx=5)



        columns = (
            "article",
            "name",
            "price",
            "discount",
            "stock",
    "image"
        )

        self.tree = ttk.Treeview(
            root,
            columns=columns,
            show="headings"
        )
        self.tree.column(
            "image",
            width=0,
            stretch=False
        )
        self.tree.heading(
            "article",
            text="Артикул"
        )

        self.tree.heading(
            "name",
            text="Название"
        )

        self.tree.heading(
            "price",
            text="Цена"
        )

        self.tree.heading(
            "discount",
            text="Скидка %"
        )

        self.tree.heading(
            "stock",
            text="Остаток"
        )

        content_frame = tk.Frame(root, bg=BG_MAIN)
        content_frame.pack(fill="both", expand=True)

        self.tree.pack_forget()

        self.tree.master = content_frame

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.image_label = tk.Label(
            content_frame,
            bg=BG_MAIN,
            text="Изображение товара"
        )

        self.image_label.pack(
            side="right",
            padx=20
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.show_image
        )

        self.tree.tag_configure(
            "discount",
            background=BG_DISCOUNT
        )

        # Кнопки администратора
        if role == "Администратор":

            admin_frame = tk.Frame(
                root,
                bg=BG_MAIN
            )

            admin_frame.pack(pady=5)
            tk.Button(
                admin_frame,
                text="Редактировать",
                bg=BG_ACCENT,
                font=FONT,
                command=self.edit_product
            ).pack(side="left", padx=5)
            tk.Button(
                admin_frame,
                text="Добавить товар",
                bg=BG_ACCENT,
                font=FONT,
                command=self.add_product
            ).pack(side="left", padx=5)

            tk.Button(
                admin_frame,
                text="Удалить товар",
                bg=BG_ACCENT,
                font=FONT,
                command=self.delete_product
            ).pack(side="left", padx=5)

        # Заказы
        if role in ("Менеджер", "Администратор"):

            tk.Button(
                root,
                text="Заказы",
                bg=BG_ACCENT,
                font=FONT,
                command=self.show_orders
            ).pack(pady=5)

        self.load_products()

    def edit_product(self):

        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Ошибка",
                "Выберите товар"
            )

            return

        values = self.tree.item(
            selected[0]
        )["values"]

        article = values[0]

        new_price = simpledialog.askfloat(
            "Редактирование",
            "Новая цена:"
        )

        if new_price is None:
            return

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE products
                SET price = %s
                WHERE article = %s
            """, (
                new_price,
                article
            ))

            conn.commit()

            cur.close()
            conn.close()

            self.refresh_products()

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )
    def refresh_tree(self, rows):

        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in rows:

            tag = ""

            if row[3] > 15:
                tag = "discount"

            self.tree.insert(
                "",
                "end",
                values=row,
                tags=(tag,)
            )
    def apply_filter(self):

        filter_type = self.filter_var.get()

        sql = """
            SELECT
                article,
                product_name,
                price,
                discount_percent,
                stock_quantity,
                image_name
            FROM products
        """

        if filter_type == "Со скидкой >15%":
            sql += " WHERE discount_percent > 15"

        elif filter_type == "Есть на складе":
            sql += " WHERE stock_quantity > 0"

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(sql)

        rows = cur.fetchall()

        cur.close()
        conn.close()

        self.refresh_tree(rows)


    def load_products(self):

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT
    article,
    product_name,
    price,
    discount_percent,
    stock_quantity,
    image_name
FROM products
                ORDER BY product_id
            """)

            products = cur.fetchall()

            cur.close()
            conn.close()

            for item in products:

                tag = ""

                if item[3] > 15:
                    tag = "discount"

                self.tree.insert(
                    "",
                    "end",
                    values=item,
                    tags=(tag,)
                )

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def refresh_products(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.load_products()

    def search_products(self):

        text = self.search_entry.get()

        sql = """
            SELECT
                article,
                product_name,
                price,
                discount_percent,
                stock_quantity,
                image_name
            FROM products
            WHERE product_name ILIKE %s
        """

        # Фильтр
        filter_type = self.filter_var.get()

        if filter_type == "Со скидкой >15%":
            sql += " AND discount_percent > 15"

        elif filter_type == "Есть на складе":
            sql += " AND stock_quantity > 0"

        # Сортировка
        sort_type = self.sort_var.get()

        if sort_type == "Цена ↑":
            sql += " ORDER BY price ASC"

        elif sort_type == "Цена ↓":
            sql += " ORDER BY price DESC"

        else:
            sql += " ORDER BY product_name"

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute(
                sql,
                (f"%{text}%",)
            )

            rows = cur.fetchall()

            cur.close()
            conn.close()

            for item in self.tree.get_children():
                self.tree.delete(item)

            for row in rows:

                tag = ""

                if row[3] > 15:
                    tag = "discount"

                self.tree.insert(
                    "",
                    "end",
                    values=row,
                    tags=(tag,)
                )

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )



    def show_image(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0]
        )["values"]

        image_name = values[5]

        if not image_name:
            return

        image_path = os.path.join(
            "images",
            image_name
        )

        if not os.path.exists(image_path):
            self.image_label.config(
                text="Файл не найден",
                image=""
            )

            return

        img = Image.open(image_path)

        img.thumbnail((250, 250))

        self.current_photo = ImageTk.PhotoImage(img)

        self.image_label.config(
            image=self.current_photo,
            text=""
        )

    def add_product(self):

        article = simpledialog.askstring(
            "Добавление товара",
            "Артикул"
        )

        if not article:
            return

        name = simpledialog.askstring(
            "Добавление товара",
            "Название"
        )

        if not name:
            return

        price = simpledialog.askfloat(
            "Добавление товара",
            "Цена"
        )

        if price is None:
            return

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO products
                (
                    article,
                    product_name,
                    unit,
                    price,
                    discount_percent,
                    stock_quantity,
                    description,
                    category_id,
                    supplier_id,
                    manufacturer_id,
                    image_name
                )
                VALUES
                (
                    %s,
                    %s,
                    'шт',
                    %s,
                    0,
                    0,
                    '',
                    1,
                    1,
                    1,
                    ''
                )
            """, (
                article,
                name,
                price
            ))

            conn.commit()

            cur.close()
            conn.close()

            self.refresh_products()

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def delete_product(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Внимание",
                "Выберите товар"
            )

            return

        article = self.tree.item(
            selected[0]
        )["values"][0]

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute(
                "DELETE FROM products WHERE article=%s",
                (article,)
            )

            conn.commit()

            cur.close()
            conn.close()

            self.refresh_products()

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def add_order(self, tree):

        order_id = simpledialog.askinteger(
            "Добавление заказа",
            "Номер заказа:"
        )

        if order_id is None:
            return

        customer_id = simpledialog.askinteger(
            "Добавление заказа",
            "ID клиента:"
        )

        if customer_id is None:
            return

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                INSERT INTO orders
                (
                    order_id,
                    customer_id,
                    order_date,
                    delivery_date,
                    pickup_point_id,
                    receive_code,
                    status_id
                )
                VALUES
                (
                    %s,
                    %s,
                    CURRENT_DATE,
                    CURRENT_DATE + 3,
                    1,
                    1111,
                    1
                )
            """, (
                order_id,
                customer_id
            ))

            conn.commit()

            cur.close()
            conn.close()

            messagebox.showinfo(
                "Успех",
                "Заказ добавлен"
            )

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def delete_order(self, tree):

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Ошибка",
                "Выберите заказ"
            )

            return

        order_id = tree.item(
            selected[0]
        )["values"][0]

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute(
                "DELETE FROM orders WHERE order_id=%s",
                (order_id,)
            )

            conn.commit()

            cur.close()
            conn.close()

            tree.delete(selected[0])

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )

    def edit_order(self, tree):

        selected = tree.selection()

        if not selected:
            messagebox.showwarning(
                "Ошибка",
                "Выберите заказ"
            )

            return

        order_id = tree.item(
            selected[0]
        )["values"][0]

        new_status = simpledialog.askinteger(
            "Редактирование",
            "Статус (1=Новый, 2=Завершен):"
        )

        if not new_status:
            return

        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                UPDATE orders
                SET status_id=%s
                WHERE order_id=%s
            """, (
                new_status,
                order_id
            ))

            conn.commit()

            cur.close()
            conn.close()

            messagebox.showinfo(
                "Успех",
                "Заказ обновлен"
            )

        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )
    def show_orders(self):

        win = tk.Toplevel()

        win.title("Заказы")
        win.geometry("800x400")

        tree = ttk.Treeview(
            win,
            columns=(
                "id",
                "client",
                "date",
                "delivery"
            ),
            show="headings"
        )

        tree.heading(
            "id",
            text="Заказ"
        )

        tree.heading(
            "client",
            text="Клиент"
        )

        tree.heading(
            "date",
            text="Дата заказа"
        )

        tree.heading(
            "delivery",
            text="Дата получения"
        )

        tree.pack(
            fill="both",
            expand=True
        )
        buttons_frame = tk.Frame(win)
        buttons_frame.pack(pady=5)

        if self.role == "Администратор":
            tk.Button(
                buttons_frame,
                text="Добавить заказ",
                command=lambda: self.add_order(tree)
            ).pack(side="left", padx=5)

            tk.Button(
                buttons_frame,
                text="Редактировать заказ",
                command=lambda: self.edit_order(tree)
            ).pack(side="left", padx=5)

            tk.Button(
                buttons_frame,
                text="Удалить заказ",
                command=lambda: self.delete_order(tree)
            ).pack(side="left", padx=5)
        try:

            conn = get_connection()
            cur = conn.cursor()

            cur.execute("""
                SELECT
                    o.order_id,
                    u.full_name,
                    o.order_date,
                    o.delivery_date
                FROM orders o
                JOIN users u
                    ON o.customer_id = u.user_id
                ORDER BY o.order_id
            """)

            rows = cur.fetchall()

            cur.close()
            conn.close()

            for row in rows:

                tree.insert(
                    "",
                    "end",
                    values=row
                )


        except Exception as e:

            messagebox.showerror(
                "Ошибка",
                str(e)
            )




if __name__ == "__main__":

    root = tk.Tk()

    LoginWindow(root)

    root.mainloop()