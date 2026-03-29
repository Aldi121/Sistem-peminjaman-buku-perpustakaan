import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime, timedelta

# ======================
# MYSQL CONNECTION
# ======================
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="library_db"
)
cursor = conn.cursor()

# ======================
# STYLE
# ======================
BG = "#0f172a"
CARD = "#1e293b"
TEXT = "#e2e8f0"
ACCENT = "#38bdf8"
GREEN = "#22c55e"
RED = "#ef4444"

FONT_TITLE = ("Segoe UI", 18, "bold")
FONT = ("Segoe UI", 11)

# ======================
# APP
# ======================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Library System PRO (MySQL)")
        self.geometry("900x550")
        self.configure(bg=BG)

        self.user_id = None
        self.username = None

        container = tk.Frame(self, bg=BG)
        container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (LoginPage, HomePage, BorrowPage, ReturnPage, AdminPage):
            frame = F(container, self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame(LoginPage)

    def show_frame(self, page):
        self.frames[page].tkraise()

# ======================
# LOGIN
# ======================
class LoginPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)

        card = tk.Frame(self, bg=CARD)
        card.place(relx=0.5, rely=0.5, anchor="center", width=350, height=250)

        tk.Label(card, text="Login", font=FONT_TITLE, bg=CARD, fg=TEXT).pack(pady=20)

        entry = tk.Entry(card)
        entry.pack(pady=10)

        def login():
            name = entry.get()
            if not name:
                messagebox.showerror("Error", "Masukkan nama!")
                return

            cursor.execute("SELECT id FROM users WHERE username=%s", (name,))
            user = cursor.fetchone()

            if user:
                controller.user_id = user[0]
            else:
                cursor.execute("INSERT INTO users (username) VALUES (%s)", (name,))
                conn.commit()
                controller.user_id = cursor.lastrowid

            controller.username = name
            controller.show_frame(HomePage)

        tk.Button(card, text="Login", bg=GREEN, fg="white", command=login).pack(pady=10)

# ======================
# HOME
# ======================
class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        self.label = tk.Label(self, font=FONT_TITLE, bg=BG, fg=TEXT)
        self.label.pack(pady=30)

        tk.Button(self, text="📚 Pinjam Buku", bg=GREEN, fg="white",
                  command=lambda: controller.show_frame(BorrowPage)).pack(pady=10)

        tk.Button(self, text="🔁 Kembalikan Buku", bg=ACCENT,
                  command=lambda: controller.show_frame(ReturnPage)).pack(pady=10)

        tk.Button(self, text="⚙ Admin Panel", bg=RED, fg="white",
                  command=lambda: controller.show_frame(AdminPage)).pack(pady=10)

    def tkraise(self, *args, **kwargs):
        self.label.config(text=f"Halo {self.controller.username}, ingin apa?")
        super().tkraise(*args, **kwargs)

# ======================
# BORROW
# ======================
class BorrowPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        tk.Label(self, text="Peminjaman Buku", font=FONT_TITLE, bg=BG, fg=TEXT).pack(pady=20)

        self.combo = ttk.Combobox(self, width=50)
        self.combo.pack(pady=10)

        def load():
            cursor.execute("SELECT id, title FROM books WHERE status='available'")
            data = cursor.fetchall()
            self.map = {t: i for i, t in data}
            self.combo['values'] = list(self.map.keys())

        def borrow():
            title = self.combo.get()
            if title not in self.map:
                messagebox.showerror("Error", "Pilih buku!")
                return

            book_id = self.map[title]
            now = datetime.now()
            due = now + timedelta(days=7)

            cursor.execute("UPDATE books SET status='borrowed' WHERE id=%s", (book_id,))
            cursor.execute("INSERT INTO transactions (user_id, book_id, borrow_date, due_date) VALUES (%s,%s,%s,%s)",
                           (controller.user_id, book_id, now.strftime("%Y-%m-%d"), due.strftime("%Y-%m-%d")))
            conn.commit()

            messagebox.showinfo("Sukses", "Buku dipinjam!")
            load()

        tk.Button(self, text="Pinjam", bg=GREEN, fg="white", command=borrow).pack(pady=10)
        tk.Button(self, text="Refresh", command=load).pack()
        tk.Button(self, text="Kembali", command=lambda: controller.show_frame(HomePage)).pack(pady=20)

        load()

# ======================
# RETURN
# ======================
class ReturnPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)
        self.controller = controller

        tk.Label(self, text="Pengembalian Buku", font=FONT_TITLE, bg=BG, fg=TEXT).pack(pady=20)

        self.combo = ttk.Combobox(self, width=50)
        self.combo.pack(pady=10)

        def load():
            cursor.execute("""
            SELECT b.id, b.title FROM transactions t
            JOIN books b ON t.book_id = b.id
            WHERE t.user_id=%s AND t.status='borrowed'
            """, (controller.user_id,))

            data = cursor.fetchall()
            self.map = {t: i for i, t in data}
            self.combo['values'] = list(self.map.keys())

        def return_book():
            title = self.combo.get()
            if title not in self.map:
                messagebox.showerror("Error", "Pilih buku!")
                return

            book_id = self.map[title]

            cursor.execute("UPDATE books SET status='available' WHERE id=%s", (book_id,))
            cursor.execute("""
            UPDATE transactions
            SET status='returned', return_date=%s
            WHERE user_id=%s AND book_id=%s AND status='borrowed'
            """, (datetime.now().strftime("%Y-%m-%d"), controller.user_id, book_id))

            conn.commit()
            messagebox.showinfo("Sukses", "Buku dikembalikan!")
            load()

        tk.Button(self, text="Kembalikan", bg=ACCENT, command=return_book).pack(pady=10)
        tk.Button(self, text="Refresh", command=load).pack()
        tk.Button(self, text="Kembali", command=lambda: controller.show_frame(HomePage)).pack(pady=20)

        load()

# ======================
# ADMIN
# ======================
class AdminPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=BG)

        tk.Label(self, text="Admin Panel", font=FONT_TITLE, bg=BG, fg=TEXT).pack(pady=20)

        title = tk.Entry(self, width=40)
        title.pack(pady=5)

        author = tk.Entry(self, width=40)
        author.pack(pady=5)

        year = tk.Entry(self, width=40)
        year.pack(pady=5)

        def add():
            if not title.get():
                messagebox.showerror("Error", "Judul wajib!")
                return

            cursor.execute("INSERT INTO books (title, author, year) VALUES (%s,%s,%s)",
                           (title.get(), author.get(), year.get()))
            conn.commit()

            messagebox.showinfo("Sukses", "Buku ditambahkan!")
            title.delete(0, tk.END)
            author.delete(0, tk.END)
            year.delete(0, tk.END)

        tk.Button(self, text="Tambah Buku", bg=GREEN, fg="white", command=add).pack(pady=10)
        tk.Button(self, text="Kembali", command=lambda: controller.show_frame(HomePage)).pack(pady=20)

# ======================
# RUN
# ======================
if __name__ == "__main__":
    app = App()
    app.mainloop()