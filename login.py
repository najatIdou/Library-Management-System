import tkinter as tk
from PIL import Image, ImageTk
from tkinter import messagebox
from dao import UserDao
from manage_win import ManageWin


def create_icon_label(parent, icon_text):
    label = tk.Label(parent, text=icon_text, font=("Arial", 14), fg="#ffffff", bg=parent["bg"])
    return label


def round_rectangle(canvas, x1, y1, x2, y2, radius=25, **kwargs):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class RoundedButton(tk.Canvas):
    def __init__(self, parent, width, height, radius, bg, fg, text, font=None, command=None):
        super().__init__(parent, width=width, height=height, bg=parent["bg"], highlightthickness=0)
        self.radius = radius
        self.bg_color = bg
        self.fg_color = fg
        self.text = text
        self.command = command
        self.font = font if font else ("Franklin Gothic Medium", 16)

        self.is_pressed = False
        self.draw_button()
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)
        self.bind("<Enter>", lambda e: self.config(cursor="hand2"))
        self.bind("<Leave>", lambda e: self.config(cursor=""))

    def draw_button(self):
        self.delete("all")
        r = self.radius
        w = int(self["width"])
        h = int(self["height"])
        # Draw rounded rectangle
        self.create_polygon(
            r, 0,
            w - r, 0,
            w, r,
            w, h - r,
            w - r, h,
            r, h,
            0, h - r,
            0, r,
            smooth=True, fill=self.bg_color, outline=""
        )
        # Draw text
        self.create_text(w // 2, h // 2, text=self.text, fill=self.fg_color, font=self.font)

    def on_press(self, event):
        self.is_pressed = True
        # Darken background color for click effect
        self.bg_color = self._darker_color(self.bg_color, 0.8)
        self.draw_button()

    def on_release(self, event):
        if self.is_pressed:
            self.is_pressed = False
            # Restore original bg color
            if self.text == "LOGIN":
                self.bg_color = "white"
                self.fg_color = "#7B2437"
            else:
                self.bg_color = "#7B2437"
                self.fg_color = "white"
            self.draw_button()
            if self.command:
                self.command()

    @staticmethod
    def _darker_color(color, factor=0.7):
        # darken the hex color
        color = color.lstrip('#')
        lv = len(color)
        rgb = tuple(int(color[i:i + lv // 3], 16) for i in range(0, lv, lv // 3))
        darker = tuple(max(0, int(c * factor)) for c in rgb)
        return "#%02x%02x%02x" % darker


def main():
    root = tk.Tk()
    root.title("Login page")
    root.geometry("400x550+520+80")
    root.resizable(False, False)
    root.configure(bg="#7B2437")

    container_width = 350
    container_height = 480
    radius = 30

    container_canvas = tk.Canvas(root, width=container_width, height=container_height,
                                 bg=root["bg"], highlightthickness=0)
    container_canvas.place(relx=0.5, rely=0.5, anchor="center")

    round_rectangle(container_canvas, 0, 0, container_width, container_height, radius=radius,
                    fill="#7B2437", outline="#7B2437")

    container = tk.Frame(container_canvas, bg="#7B2437")
    container.place(x=radius // 2, y=radius // 2, width=container_width - radius, height=container_height - radius)

    user_img = Image.open("D:/PycharmProjects/pythonProject1/images/user.png").resize((80, 80), Image.Resampling.LANCZOS)
    user_photo = ImageTk.PhotoImage(user_img)

    user_icon_label = tk.Label(container, image=user_photo, bg="#7B2437")
    user_icon_label.image = user_photo
    user_icon_label.pack(pady=(20, 20))

    login_label = tk.Label(container, text="User Login", font=("MingLiU-ExtB", 24), fg="white", bg="#7B2437")
    login_label.pack(pady=(0, 30))

    email_frame = tk.Frame(container, bg="#7B2437")
    email_frame.pack(fill="x", pady=10)

    email_icon = create_icon_label(email_frame, "\u2709")
    email_icon.pack(side="left", padx=(0, 10))

    email_entry = tk.Entry(email_frame, font=("Courier New", 12), fg="#7a7a7a", bg="#7B2437",
                           bd=0, insertbackground="#ffffff", highlightthickness=0)
    email_entry.insert(0, "Username")
    email_entry.pack(fill="x", expand=True)

    password_frame = tk.Frame(container, bg="#7B2437")
    password_frame.pack(fill="x", pady=10)

    password_icon = create_icon_label(password_frame, "\U0001F512")
    password_icon.pack(side="left", padx=(0, 10))

    password_entry = tk.Entry(password_frame, font=("Courier New", 12), fg="#7a7a7a", bg="#7B2437",
                              bd=0, insertbackground="#ffffff", highlightthickness=0, show="")
    password_entry.insert(0, "Password")
    password_entry.pack(fill="x", expand=True)

    buttons_frame = tk.Frame(container, bg="#7B2437")
    buttons_frame.pack(fill="x", pady=10)

    def login():
        username = email_entry.get()
        password = password_entry.get()

        # Make placeholders empty strings
        if username == "Username":
            username = ""
        if password == "Password":
            password = ""

        if not username or not password:
            messagebox.showerror(title='Error', message='Username and password cannot be empty!')
            return

        userDao = UserDao()
        if userDao.login(username, password):
            root.withdraw()
            ManageWin(root)
        else:
            messagebox.showerror(title='Error', message='Username or password is wrong!!!')

    def on_cancel():
        root.destroy()

    # Rounded LOGIN button
    login_button = RoundedButton(
        buttons_frame, width=150, height=40, radius=20,
        bg="white", fg="#7B2437", text="LOGIN",
        font=("Franklin Gothic Medium", 16, "bold"), command=login
    )
    login_button.pack(side="left", fill="x", expand=True, padx=(0, 5))

    # Rounded CANCEL button
    cancel_button = RoundedButton(
        buttons_frame, width=150, height=40, radius=20,
        bg="white", fg="#7B2437", text="CANCEL",
        font=("Franklin Gothic Medium", 16, "bold"), command=on_cancel
    )
    cancel_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

    # Placeholder handlers
    def on_entry_click(event, entry, placeholder):
        if entry.get() == placeholder:
            entry.delete(0, "end")
            if entry == password_entry:
                entry.config(show="*")
            entry.config(fg="#ffffff")

    def on_focusout(event, entry, placeholder):
        if entry.get() == "":
            entry.insert(0, placeholder)
            if entry == password_entry:
                entry.config(show="")
            entry.config(fg="#7a7a7a")

    for entry, placeholder in [(email_entry, "Username"), (password_entry, "Password")]:
        entry.bind("<FocusIn>", lambda e, ent=entry, ph=placeholder: on_entry_click(e, ent, ph))
        entry.bind("<FocusOut>", lambda e, ent=entry, ph=placeholder: on_focusout(e, ent, ph))

    root.mainloop()


if __name__ == "__main__":
    main()
