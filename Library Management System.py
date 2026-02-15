import json
import tkinter as tk
from tkinter import messagebox


# =========================
# Models
# =========================

class Book:
    def __init__(self, book_id, title, author):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.is_available = True

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        book = Book(data["book_id"], data["title"], data["author"])
        book.is_available = data["is_available"]
        return book


class User:
    MAX_LIMIT = 3

    def __init__(self, user_id, name):
        self.user_id = user_id
        self.name = name
        self.borrowed_books = []

    def borrow(self, book_id):
        if len(self.borrowed_books) >= self.MAX_LIMIT:
            raise Exception("Borrow limit reached (3 books).")
        self.borrowed_books.append(book_id)

    def return_book(self, book_id):
        self.borrowed_books.remove(book_id)

    def to_dict(self):
        return self.__dict__

    @staticmethod
    def from_dict(data):
        user = User(data["user_id"], data["name"])
        user.borrowed_books = data["borrowed_books"]
        return user


# =========================
# Storage
# =========================

class Storage:
    FILE = "library_data.json"

    @classmethod
    def save(cls, books, users):
        data = {
            "books": [b.to_dict() for b in books],
            "users": [u.to_dict() for u in users]
        }
        with open(cls.FILE, "w") as f:
            json.dump(data, f, indent=4)

    @classmethod
    def load(cls):
        try:
            with open(cls.FILE, "r") as f:
                data = json.load(f)
            books = [Book.from_dict(b) for b in data["books"]]
            users = [User.from_dict(u) for u in data["users"]]
            return books, users
        except:
            return [], []


# =========================
# Library Logic
# =========================

class Library:
    def __init__(self):
        self.books, self.users = Storage.load()

    def add_book(self, title, author):
        book_id = len(self.books) + 1
        book = Book(book_id, title, author)
        self.books.append(book)
        self.save()

    def add_user(self, name):
        user_id = len(self.users) + 1
        user = User(user_id, name)
        self.users.append(user)
        self.save()

    def borrow_book(self, user_id, book_id):
        user = self.users[user_id - 1]
        book = self.books[book_id - 1]

        if not book.is_available:
            raise Exception("Book already borrowed.")

        user.borrow(book_id)
        book.is_available = False
        self.save()

    def return_book(self, user_id, book_id):
        user = self.users[user_id - 1]
        book = self.books[book_id - 1]

        user.return_book(book_id)
        book.is_available = True
        self.save()

    def save(self):
        Storage.save(self.books, self.users)


# =========================
# GUI Layer
# =========================

class LibraryGUI:
    def __init__(self, root):
        self.library = Library()
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("600x500")

        self.create_widgets()
        self.refresh_lists()

    def create_widgets(self):

        # ----- Add Book -----
        tk.Label(self.root, text="Title").pack()
        self.title_entry = tk.Entry(self.root)
        self.title_entry.pack()

        tk.Label(self.root, text="Author").pack()
        self.author_entry = tk.Entry(self.root)
        self.author_entry.pack()

        tk.Button(self.root, text="Add Book", command=self.add_book).pack(pady=5)

        # ----- Add User -----
        tk.Label(self.root, text="User Name").pack()
        self.user_entry = tk.Entry(self.root)
        self.user_entry.pack()

        tk.Button(self.root, text="Add User", command=self.add_user).pack(pady=5)

        # ----- Borrow / Return -----
        tk.Label(self.root, text="User ID").pack()
        self.borrow_user = tk.Entry(self.root)
        self.borrow_user.pack()

        tk.Label(self.root, text="Book ID").pack()
        self.borrow_book = tk.Entry(self.root)
        self.borrow_book.pack()

        tk.Button(self.root, text="Borrow Book", command=self.borrow_book_action).pack(pady=5)
        tk.Button(self.root, text="Return Book", command=self.return_book_action).pack(pady=5)

        # ----- Lists -----
        tk.Label(self.root, text="Books").pack()
        self.books_list = tk.Listbox(self.root, width=70)
        self.books_list.pack()

        tk.Label(self.root, text="Users").pack()
        self.users_list = tk.Listbox(self.root, width=70)
        self.users_list.pack()

    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        if title and author:
            self.library.add_book(title, author)
            self.refresh_lists()
            messagebox.showinfo("Success", "Book added successfully")

    def add_user(self):
        name = self.user_entry.get()
        if name:
            self.library.add_user(name)
            self.refresh_lists()
            messagebox.showinfo("Success", "User added successfully")

    def borrow_book_action(self):
        try:
            user_id = int(self.borrow_user.get())
            book_id = int(self.borrow_book.get())
            self.library.borrow_book(user_id, book_id)
            self.refresh_lists()
            messagebox.showinfo("Success", "Book borrowed successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def return_book_action(self):
        try:
            user_id = int(self.borrow_user.get())
            book_id = int(self.borrow_book.get())
            self.library.return_book(user_id, book_id)
            self.refresh_lists()
            messagebox.showinfo("Success", "Book returned successfully")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh_lists(self):
        self.books_list.delete(0, tk.END)
        for book in self.library.books:
            status = "Available" if book.is_available else "Borrowed"
            self.books_list.insert(tk.END, f"{book.book_id}. {book.title} - {book.author} ({status})")

        self.users_list.delete(0, tk.END)
        for user in self.library.users:
            self.users_list.insert(tk.END, f"{user.user_id}. {user.name} | Borrowed: {user.borrowed_books}")


# =========================
# Run App
# =========================

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryGUI(root)
    root.mainloop()
