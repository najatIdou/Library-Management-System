from tkinter import *
from tkinter import ttk, messagebox
import tkinter as tk
from tkinter.filedialog import askopenfile, asksaveasfile, askopenfilename, asksaveasfilename
import uuid
from tkinter import font as tkfont
from PIL import Image, ImageTk
import os

from openpyxl.reader.excel import load_workbook
from openpyxl.workbook import Workbook

from jsonutil import BaseJson
from excel_util import ExcelUtil


# Rounded Button Widget
class RoundedButton(Canvas):
    def __init__(self, parent, width=180, height=40, radius=20,
                 bg='#8B3A3A', fg='white', font=None, text='', command=None, **kwargs):
        super().__init__(parent, width=width, height=height,
                         bg=parent['bg'], highlightthickness=0, **kwargs)
        self.radius = radius
        self.bg = bg
        self.fg = fg
        self.font = font if font else ('Arial', 12, 'bold')
        self.text = text
        self.command = command

        self.rect = self.create_rounded_rect(2, 2, width - 2, height - 2,
                                             radius, fill=bg, outline=bg)
        self.text_id = self.create_text(width // 2, height // 2, text=text,
                                        fill=fg, font=self.font)

        self.tag_bind("all", "<Button-1>", self._on_click)
        self.bind("<Enter>", lambda e: self.config(cursor='hand2'))
        self.bind("<Leave>", lambda e: self.config(cursor=''))

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)

    def _on_click(self, event):
        if self.command:
            self.command()


# Main Window
class ManageWin:
    def __init__(self, parent=None):
        # If a parent is given, create Toplevel, else create new root
        if parent:
            self.root = tk.Toplevel(parent)
        else:
            self.root = tk.Tk()
        self.root.title("Management Interface")
        self.root.geometry('1400x800+5+50')
        self.root.configure(bg='#7B2437')

        self.leftMenu = Frame(self.root, width=200, bg='#5C1A26')
        self.leftMenu.pack(side='left', fill='y')
        self.mainArea = Frame(self.root, bg='#F0F0F0')
        self.mainArea.pack(side='right', fill='both', expand=True)

        self.createSidebar()
        self.initFrames()
        self.root.mainloop()

    def createSidebar(self):
        btn_opts = {'width': 250, 'height': 40, 'radius': 20,
                    'bg': 'white', 'fg': '#7B2437',
                    'font': ('Arial', 14, 'bold')}
        buttons = [
            ("📚 Book Management", self.showListFrame),
            ("📂 Import", self.import_data),
            ("📤 Export", self.export_data),
            ("ℹ About Us", self.showAboutFrame),
            ("🔓 Log Out", self.quit)
        ]
        for text, cmd in buttons:
            RoundedButton(self.leftMenu, text=text, command=cmd, **btn_opts).pack(
                pady=10, fill='x', padx=20)

    def initFrames(self):
        self.welcomeFrame = WelcomeFrame(self.mainArea)
        self.listFrame = ListFrame(self.mainArea, self)
        self.aboutFrame = AboutFrame(self.mainArea)
        self.addFrame = AddFrame(self.mainArea, self)
        self.updateFrame = UpdateFrame(self.mainArea, self)

        self.current_frame = None
        self.showWelcome()

    def showFrame(self, frame):
        if self.current_frame:
            self.current_frame.pack_forget()
        self.current_frame = frame
        self.current_frame.pack(fill='both', expand=True)

    def showWelcome(self):
        self.showFrame(self.welcomeFrame)

    def showListFrame(self):
        self.listFrame.reload()
        self.showFrame(self.listFrame)

    def showAddFrame(self):
        self.showFrame(self.addFrame)

    def showAboutFrame(self):
        self.showFrame(self.aboutFrame)

    def showUpdateFrame(self, book_id, book_data):
        self.updateFrame.load_book(book_id, book_data)
        self.showFrame(self.updateFrame)

    def import_data(self):
        filepath = askopenfilename(
            title='Open File',
            filetypes=[('Excel File', '*.xlsx')]
        )
        if not filepath:
            return

        try:
            wb = load_workbook(filepath)
            sheet = wb.active

            # Read headers
            headers = [cell.value for cell in sheet[1]]

            data = []
            for row in sheet.iter_rows(min_row=2, values_only=True):
                book = {headers[i]: str(value) if value is not None else ""
                        for i, value in enumerate(row)}
                data.append(book)

            # Merge with existing data
            existing_data = BaseJson.readJson('books.json') or []
            existing_data.extend(data)

            BaseJson.saveToJson(existing_data, 'books.json')
            messagebox.showinfo("Import", f"Imported {len(data)} book(s)!")
            self.showListFrame()

        except Exception as e:
            messagebox.showerror("Error", f"Import failed: {str(e)}")

    def export_data(self):
        filepath = asksaveasfilename(
            title='Save File',
            defaultextension='.xlsx',
            filetypes=[('Excel File', '*.xlsx')]
        )
        if not filepath:
            return

        data = BaseJson.readJson('books.json') or []
        if not data:
            messagebox.showwarning("Warning", "No books to export!")
            return

        # Define column order and headers
        headers = ["id", "bookName", "bookPrice", "bookAuthor", "pubcom", "year", "category", "image"]

        try:
            wb = Workbook()
            sheet = wb.active
            sheet.append(headers)

            for book in data:
                # Ensure all fields exist, fill missing ones with empty strings
                row = [str(book.get(header, "")) for header in headers]
                sheet.append(row)

            wb.save(filepath)
            messagebox.showinfo("Export", f"Exported {len(data)} book(s) to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {str(e)}")

    def quit(self):
        if messagebox.askyesno(title='Alert',
                               message='Are you sure you want to log out?'):
            self.root.destroy()


# Frames Definitions
class WelcomeFrame(Frame):
    def __init__(self, parent):
        super().__init__(parent, bg='#7B2437')
        Label(self, text='Welcome to the library\n\nmanagement system',
              background='#7B2437', foreground='#F5FFFA',
              font=('MingLiU-ExtB', 35, 'bold')).place(
            relx=0.5, rely=0.5, anchor='center')


class AboutFrame(Frame):
    def __init__(self, parent):
        super().__init__(parent, bg='#7B2437')
        content = Frame(self, bg='#7B2437')
        content.place(relx=0.5, rely=0.5, anchor='center')
        items = [
            ('Version：V1.0.0.0.1', ('MS Gothic', 20, 'bold')),
            ('Team member：NAJAT IDOUHAZLI', ('MS Gothic', 20, 'bold')),
            ('Copyright © 2025 by Najat Idouhazli All rights reserved',
             ('MS Gothic', 20, 'bold'))
        ]
        for txt, fnt in items:
            Label(content, text=txt, foreground='white',
                  background='#7B2437', font=fnt).pack(pady=6)


class ListFrame(Frame):
    def __init__(self, parent, manage_win):
        super().__init__(parent)
        self.manage_win = manage_win
        # To keep track of sort direction for each column
        self.sort_direction = {}
        # To cache loaded images
        self.image_cache = {}

        # Search Frame
        search_frame = Frame(self, bg='#F0F0F0')
        search_frame.grid(row=0, column=0, columnspan=5, sticky='ew', padx=20, pady=(20, 0))

        Label(search_frame, text="Search:", bg='#F0F0F0', font=('Arial', 12)).pack(side=LEFT, padx=(0, 10))
        self.search_var = StringVar()
        self.search_entry = Entry(search_frame, textvariable=self.search_var, font=('Arial', 12), width=40)
        self.search_entry.pack(side=LEFT, padx=(0, 10))
        self.search_entry.bind('<KeyRelease>', self.perform_search)

        Button(search_frame, text="Clear", command=self.clear_search, bg='#7B2437', fg='white',
               font=('Arial', 12)).pack(side=LEFT)

        tree_font = tkfont.Font(family='Arial', size=12)
        header_font = tkfont.Font(family='Arial', size=14, weight='bold')

        style = ttk.Style()
        style.theme_use('default')

        # Configure Treeview style
        style.configure("Treeview",
                        background="#7B2437",
                        foreground="white",
                        rowheight=120,
                        font=tree_font,
                        fieldbackground="#7B2437",
                        bordercolor="#FFFFFF",
                        borderwidth=1
                        )

        # Configure Treeview heading style
        style.configure("Treeview.Heading",
                        font=header_font,
                        relief="raised",
                        background="#ffffff",
                        foreground="#7B2437",
                        borderwidth=4
                        )

        # Configure selection style
        style.map("Treeview",
                  background=[('selected', '#20090d')],
                  foreground=[('selected', 'white')]
                  )

        style.map("Treeview.Heading",
                  background=[('active', '#7B2437'), ('pressed', '#7B2437')],
                  foreground=[('active', '#ffffff'), ('pressed', '#cccccc')]
                  )

        style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])

        headers = ['Book Title', 'Book Prices', 'Book Author', 'Publisher', 'Category']
        self.table = ttk.Treeview(self, columns=headers, show='tree headings')

        # Configure image column
        self.table.column('#0', width=150, anchor=CENTER, stretch=False)
        self.table.heading('#0', text='Cover')

        for col in headers:
            self.table.heading(col, text=col, command=lambda c=col: self.sort_column(c))
            self.table.column(col, width=150, anchor=CENTER)
            # False for ascending and True for descending
            self.sort_direction[col] = False

        self.table.grid(row=1, column=0, columnspan=4,
                        pady=20, padx=20, sticky='nsew')
        vsb = ttk.Scrollbar(self, orient="vertical",
                            command=self.table.yview)
        vsb.grid(row=1, column=4, sticky='ns')
        hsb = ttk.Scrollbar(self, orient="horizontal",
                            command=self.table.xview)
        hsb.grid(row=2, column=0, columnspan=4, sticky='ew')
        self.table.configure(yscrollcommand=vsb.set,
                             xscrollcommand=hsb.set)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        self.grid_columnconfigure(3, weight=1)

        self.table.tag_configure('oddrow', background='#6A324A')
        self.table.tag_configure('evenrow', background='#7B2437')
        self.reload()

        btn_font = ('MingLiU-ExtB', 14, 'bold')
        Button(self, text='Add Book', font=btn_font,
               fg='white', bg='#7B2437',
               command=self.manage_win.showAddFrame).grid(
            row=3, column=0, padx=15, pady=15, sticky='ew')
        Button(self, text='Delete Book', font=btn_font,
               fg='white', bg='#7B2437', command=self.delRow).grid(
            row=3, column=1, padx=15, pady=15, sticky='ew')
        Button(self, text='Update Book', font=btn_font,
               fg='white', bg='#7B2437',
               command=self.updateBook).grid(
            row=3, column=2, padx=15, pady=15, sticky='ew')

    def load_image(self, path, size=(120, 160)):
        #Load and resize image, using cache to avoid reloading
        if not path or not os.path.exists(path):
            # Return to default image if the path doesn't exist
            default_img = Image.new('RGB', size, color='#5C1A26')
            return ImageTk.PhotoImage(default_img)

        if path in self.image_cache:
            return self.image_cache[path]

        try:
            img = Image.open(path)
            img.thumbnail(size)
            photo = ImageTk.PhotoImage(img)
            self.image_cache[path] = photo
            return photo
        except:
            default_img = Image.new('RGB', size, color='#5C1A26')
            return ImageTk.PhotoImage(default_img)

    def sort_column(self, col):
        #Sort treeview contents when a column header is clicked
        data = [(self.table.set(child, col), child) for child in self.table.get_children('')]

        # Determine sort direction
        self.sort_direction[col] = not self.sort_direction[col]

        # Sort the data
        data.sort(reverse=self.sort_direction[col])

        # Rearrange items in sorted positions
        for index, (val, child) in enumerate(data):
            self.table.move(child, '', index)

        # Reverse the sort direction for next time
        self.table.heading(col, command=lambda: self.sort_column(col))

    def perform_search(self, event=None):
        search_term = self.search_var.get().lower()

        if not search_term:
            self.reload()
            return

        items = self.table.get_children()
        for item in items:
            values = [str(v).lower() for v in self.table.item(item)['values']]
            if any(search_term in val for val in values):
                self.table.selection_add(item)
                self.table.focus(item)
            else:
                self.table.selection_remove(item)

    def clear_search(self):
        self.search_var.set("")
        self.reload()

    def reload(self):
        self.table.delete(*self.table.get_children())
        data = BaseJson.readJson('books.json') or []
        for i, item in enumerate(data):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            book_id = item.get('id')

            # Load image
            image_path = item.get('image', '')
            img = self.load_image(image_path)

            # Keep a reference to avoid garbage collection
            self.image_cache[book_id] = img

            # Insert item with image
            self.table.insert('', END, iid=book_id,
                              text='',
                              image=img,
                              values=(
                                  item.get('bookName'),
                                  item.get('bookPrice'),
                                  item.get('bookAuthor'),
                                  item.get('pubcom'),
                                  item.get('category', 'N/A')
                              ),
                              tags=(tag,))

    def updateBook(self):
        selected_items = self.table.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select a book to update!")
            return
        if len(selected_items) > 1:
            messagebox.showwarning("Warning", "Please select only one book to update!")
            return

        book_id = selected_items[0]
        data = BaseJson.readJson('books.json') or []
        for book in data:
            if book.get('id') == book_id:
                self.manage_win.showUpdateFrame(book_id, book)
                return

        messagebox.showerror("Error", "Selected book not found.")

    def delRow(self):
        selected_items = self.table.selection()
        if not selected_items:
            messagebox.showwarning("Warning", "Please select a book to delete!")
            return

        data = BaseJson.readJson('books.json') or []

        # Get the IDs of selected items
        selected_ids = set(selected_items)

        # Keep only books whose IDs are NOT selected
        updated_data = [book for book in data if book.get('id') not in selected_ids]

        if len(updated_data) == len(data):
            messagebox.showwarning("Warning", "No matching book found to delete.")
            return

        BaseJson.saveToJson(updated_data, 'books.json')
        self.reload()
        messagebox.showinfo("Deleted", "Selected book(s) deleted successfully!")


class AddFrame(Frame):
    def __init__(self, parent, manage_win):
        super().__init__(parent)
        self.manage_win = manage_win
        self.image_path = ""
        self.createWidgets()

    def createWidgets(self):
        font_title = ('MingLiU-ExtB', 40, 'bold')
        font_label = ('MingLiU-ExtB', 18, 'bold')
        font_entry = ('Arial', 16)

        Label(self, text='Add Book', font=font_title,
              bg='#F0F0F0').grid(
            row=0, column=0, columnspan=2, pady=(40, 30))

        form_frame = Frame(self, bg='#F0F0F0')
        form_frame.grid(row=1, column=0, columnspan=2, padx=100)

        # Category options
        categories = [
            "Science Fiction", "Fantasy", "Mystery",
            "Romance", "Thriller", "Biography",
            "History", "Self-Help", "Science",
            "Technology", "Art", "Cooking"
        ]

        labels = ['Book Name:', 'Book Price:', 'Book Author:', 'Publisher:', 'Category:']
        self.entries = {}
        for i, text in enumerate(labels[:-1]):
            Label(form_frame, text=text, font=font_label,
                  bg='#F0F0F0', anchor='e', width=15).grid(
                row=i, column=0, pady=12, sticky=E)
            ent = Entry(form_frame, font=font_entry, width=30)
            ent.grid(row=i, column=1, pady=12, sticky=W)
            self.entries[text] = ent

        # Category dropdown
        Label(form_frame, text='Category:', font=font_label,
              bg='#F0F0F0', anchor='e', width=15).grid(
            row=len(labels) - 1, column=0, pady=12, sticky=E)
        self.category_var = StringVar()
        self.category_dropdown = ttk.Combobox(form_frame, textvariable=self.category_var,
                                              values=categories, font=font_entry, width=28)
        self.category_dropdown.grid(row=len(labels) - 1, column=1, pady=12, sticky=W)
        self.category_dropdown.current(0)

        # Image selection
        img_frame = Frame(form_frame, bg='#F0F0F0')
        img_frame.grid(row=len(labels), column=0, columnspan=2, pady=12, sticky='ew')

        Label(img_frame, text='Cover Image:', font=font_label,
              bg='#F0F0F0', anchor='e', width=15).grid(row=0, column=0, sticky=E)

        self.img_btn = Button(img_frame, text="Select Image",
                              command=self.select_image,
                              bg='#7B2437', fg='white',
                              font=('Arial', 12))
        self.img_btn.grid(row=0, column=1, sticky=W)

        # Image preview
        self.img_preview = Label(img_frame, bg='#F0F0F0')
        self.img_preview.grid(row=1, column=1, sticky=W, pady=10)

        btn_frame = Frame(self, bg='#F0F0F0')
        btn_frame.grid(row=2, column=0, columnspan=2, pady=40)

        RoundedButton(btn_frame, text='Submit',
                      width=140, height=45, radius=22,
                      bg='#7B2437',
                      fg='white',
                      font=('Arial', 16, 'bold'),
                      command=self.submit).grid(row=0, column=0, padx=30)
        RoundedButton(btn_frame, text='Cancel',
                      width=140, height=45, radius=22,
                      bg='#7B2437',
                      fg='white',
                      font=('Arial', 16, 'bold'),
                      command=self.manage_win.showListFrame).grid(
            row=0, column=1, padx=30)

    def select_image(self):
        filetypes = [
            ('Image files', '*.jpg *.jpeg *.png'),
            ('All files', '*.*')
        ]
        filename = askopenfilename(title="Select Book Cover", filetypes=filetypes)
        if filename:
            self.image_path = filename
            self.show_image_preview(filename)

    def show_image_preview(self, path):
        try:
            img = Image.open(path)
            # Resize for preview
            img.thumbnail((150, 200))
            photo = ImageTk.PhotoImage(img)
            self.img_preview.config(image=photo)
            self.img_preview.image = photo
        except:
            messagebox.showerror("Error", "Could not load the selected image")

    def submit(self):
        name = self.entries['Book Name:'].get().strip()
        price = self.entries['Book Price:'].get().strip()
        author = self.entries['Book Author:'].get().strip()
        pubcom = self.entries['Publisher:'].get().strip()
        category = self.category_var.get().strip()

        if not (name and price and author and pubcom and category):
            messagebox.showwarning("Warning", "Please fill all required fields!")
            return

        try:
            float(price)
        except ValueError:
            messagebox.showwarning("Warning", "Price must be a valid number!")
            return

        data = BaseJson.readJson('books.json') or []
        new_book = {
            "id": str(uuid.uuid4()),
            "bookName": name,
            "bookPrice": price,
            "bookAuthor": author,
            "pubcom": pubcom,
            "category": category,
            "image": self.image_path if self.image_path else ""
        }
        data.append(new_book)
        BaseJson.saveToJson(data, 'books.json')
        messagebox.showinfo("Success", "Book added successfully!")

        # empty the form
        for ent in self.entries.values():
            ent.delete(0, END)
        self.category_var.set("")
        self.image_path = ""
        self.img_preview.config(image='')
        self.img_preview.image = None

        self.manage_win.showListFrame()


class UpdateFrame(Frame):
    def __init__(self, parent, manage_win):
        super().__init__(parent)
        self.manage_win = manage_win
        self.book_id = None
        self.image_path = ""
        self.createWidgets()

    def createWidgets(self):
        font_title = ('MingLiU-ExtB', 40, 'bold')
        font_label = ('MingLiU-ExtB', 18, 'bold')
        font_entry = ('Arial', 16)

        Label(self, text='Update Book', font=font_title, bg='#F0F0F0').grid(
            row=0, column=0, columnspan=2, pady=(40, 30))

        self.form_frame = Frame(self, bg='#F0F0F0')
        self.form_frame.grid(row=1, column=0, columnspan=2, padx=100)

        # Category options
        categories = [
            "Science Fiction", "Fantasy", "Mystery",
            "Romance", "Thriller", "Biography",
            "History", "Self-Help", "Science",
            "Technology", "Art", "Cooking"
        ]

        labels = ['Book Name:', 'Book Price:', 'Book Author:', 'Publisher:']
        self.entries = {}
        for i, text in enumerate(labels):
            Label(self.form_frame, text=text, font=font_label,
                  bg='#F0F0F0', anchor='e', width=15).grid(
                row=i, column=0, pady=12, sticky=E)
            ent = Entry(self.form_frame, font=font_entry, width=30)
            ent.grid(row=i, column=1, pady=12, sticky=W)
            self.entries[text] = ent

        # Category dropdown
        Label(self.form_frame, text='Category:', font=font_label,
              bg='#F0F0F0', anchor='e', width=15).grid(
            row=len(labels), column=0, pady=12, sticky=E)
        self.category_var = StringVar()
        self.category_dropdown = ttk.Combobox(self.form_frame, textvariable=self.category_var,
                                              values=categories, font=font_entry, width=28)
        self.category_dropdown.grid(row=len(labels), column=1, pady=12, sticky=W)

        # Image selection
        img_frame = Frame(self.form_frame, bg='#F0F0F0')
        img_frame.grid(row=len(labels) + 1, column=0, columnspan=2, pady=12, sticky='ew')

        Label(img_frame, text='Cover Image:', font=font_label,
              bg='#F0F0F0', anchor='e', width=15).grid(row=0, column=0, sticky=E)

        self.img_btn = Button(img_frame, text="Select Image",
                              command=self.select_image,
                              bg='#7B2437', fg='white',
                              font=('Arial', 12))
        self.img_btn.grid(row=0, column=1, sticky=W)

        # Image preview
        self.img_preview = Label(img_frame, bg='#F0F0F0')
        self.img_preview.grid(row=1, column=1, sticky=W, pady=10)

        btn_frame = Frame(self, bg='#F0F0F0')
        btn_frame.grid(row=2, column=0, columnspan=2, pady=40)

        RoundedButton(btn_frame, text='Save Changes',
                      width=160, height=45, radius=22, bg='#7B2437',
                      fg='white', font=('Arial', 16, 'bold'),
                      command=self.submit).grid(row=0, column=0, padx=30)
        RoundedButton(btn_frame, text='Cancel',
                      width=140, height=45, radius=22, bg='#7B2437',
                      fg='white', font=('Arial', 16, 'bold'),
                      command=self.manage_win.showListFrame).grid(row=0, column=1, padx=30)

    def select_image(self):
        filetypes = [
            ('Image files', '*.jpg *.jpeg *.png'),
            ('All files', '*.*')
        ]
        filename = askopenfilename(title="Select Book Cover", filetypes=filetypes)
        if filename:
            self.image_path = filename
            self.show_image_preview(filename)

    def show_image_preview(self, path):
        try:
            img = Image.open(path)
            img.thumbnail((150, 200))
            photo = ImageTk.PhotoImage(img)
            self.img_preview.config(image=photo)
            self.img_preview.image = photo
        except:
            messagebox.showerror("Error", "Could not load the selected image")

    def load_book(self, book_id, book_data):
        self.book_id = book_id
        self.entries['Book Name:'].delete(0, END)
        self.entries['Book Price:'].delete(0, END)
        self.entries['Book Author:'].delete(0, END)
        self.entries['Publisher:'].delete(0, END)

        self.entries['Book Name:'].insert(0, book_data['bookName'])
        self.entries['Book Price:'].insert(0, book_data['bookPrice'])
        self.entries['Book Author:'].insert(0, book_data['bookAuthor'])
        self.entries['Publisher:'].insert(0, book_data['pubcom'])

        # Set category
        self.category_var.set(book_data.get('category', ''))

        # Load image if exists
        self.image_path = book_data.get('image', '')
        if self.image_path:
            self.show_image_preview(self.image_path)

    def submit(self):
        if not self.book_id:
            messagebox.showerror("Error", "No book selected for update.")
            return

        name = self.entries['Book Name:'].get().strip()
        price = self.entries['Book Price:'].get().strip()
        author = self.entries['Book Author:'].get().strip()
        pubcom = self.entries['Publisher:'].get().strip()
        category = self.category_var.get().strip()

        if not (name and price and author and pubcom and category):
            messagebox.showwarning("Warning", "Please fill all required fields!")
            return

        try:
            float(price)
        except ValueError:
            messagebox.showwarning("Warning", "Price must be a valid number!")
            return

        data = BaseJson.readJson('books.json') or []
        for book in data:
            if book.get('id') == self.book_id:
                book['bookName'] = name
                book['bookPrice'] = price
                book['bookAuthor'] = author
                book['pubcom'] = pubcom
                book['category'] = category
                if self.image_path:
                    book['image'] = self.image_path
                break

        BaseJson.saveToJson(data, 'books.json')
        messagebox.showinfo("Success", "Book updated successfully!")
        self.manage_win.showListFrame()


if __name__ == '__main__':
    ManageWin()