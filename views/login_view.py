import tkinter as tk
from tkinter import messagebox
from controllers import auth_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Login Screen
# The first screen the user sees. Collects username and password,
# then asks the controller to validate them.
#
# Inherits from tk.Frame — this makes it a widget that can be placed
# inside the main window by the App class in main.py.
# ──────────────────────────────────────────────────────────────────────────────


class LoginView(tk.Frame):

    def __init__(self, parent, app):
        """
        parent — the root tkinter window (passed by App._swap)
        app    — the App instance, used to call navigation methods
                 like app.show_home() and app.show_register()
        """
        super().__init__(parent, bg=BG)  # initialize as a grey Frame
        self.app = app
        self._build()

    def _build(self):
        """
        Constructs all widgets on the login screen.

        Layout:
          - A white card (400x480) is placed at the exact center using .place()
            with relx=0.5, rely=0.5, anchor="center" — this keeps it centered
            even when the user resizes the window.
          - Inside the card: title, username entry, password entry, two buttons.
        """
        # White centered card
        card = tk.Frame(self, bg=WHITE, relief="flat", bd=0)
        card.place(relx=0.5, rely=0.5, anchor="center", width=400, height=480)

        # App title
        tk.Label(card, text="Elite", font=("Helvetica", 32, "bold"),
                 fg=BLUE, bg=WHITE).pack(pady=(40, 0))
        tk.Label(card, text="Social Media", font=("Helvetica", 14),
                 fg=TEXT_LIGHT, bg=WHITE).pack(pady=(0, 30))

        # Username field
        tk.Label(card, text="Username", font=FONT_NORMAL, fg=TEXT, bg=WHITE,
                 anchor="w").pack(fill="x", padx=40)
        self.username_entry = tk.Entry(card, font=FONT_NORMAL, relief="solid",
                                       bd=1, fg=TEXT)
        self.username_entry.pack(fill="x", padx=40, ipady=8, pady=(4, 16))

        # Password field — show="*" hides characters as the user types
        tk.Label(card, text="Password", font=FONT_NORMAL, fg=TEXT, bg=WHITE,
                 anchor="w").pack(fill="x", padx=40)
        self.password_entry = tk.Entry(card, font=FONT_NORMAL, show="*",
                                        relief="solid", bd=1, fg=TEXT)
        self.password_entry.pack(fill="x", padx=40, ipady=8, pady=(4, 24))

        # Login button — calls _login() on click
        login_btn = tk.Button(card, text="Log In", font=FONT_BTN,
                              bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                              activebackground=BLUE_DARK, activeforeground=WHITE,
                              command=self._login)
        login_btn.pack(fill="x", padx=40, ipady=10)

        # Visual separator between the two buttons
        sep_frame = tk.Frame(card, bg=WHITE)
        sep_frame.pack(fill="x", padx=40, pady=20)
        tk.Frame(sep_frame, bg=BORDER, height=1).pack(fill="x", pady=8)

        # Register button — navigates to the registration screen
        reg_btn = tk.Button(card, text="Create new account", font=FONT_BTN,
                            bg=GREEN, fg=WHITE, relief="flat", cursor="hand2",
                            activebackground="#1e8c4e", activeforeground=WHITE,
                            command=self.app.show_register)
        reg_btn.pack(padx=80, ipady=8)

        # Allow pressing Enter key to submit from either field
        self.username_entry.bind("<Return>", lambda e: self._login())
        self.password_entry.bind("<Return>", lambda e: self._login())

    def _login(self):
        """
        Called when the user clicks "Log In" or presses Enter.

        1. Reads and trims the entered username/password
        2. Asks auth_controller to validate the credentials
        3. On success: navigates to the home screen
        4. On failure: shows an error popup
        """
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        success, result = auth_controller.login(username, password)
        if success:
            self.app.show_home(username)        # navigate to main app
        else:
            messagebox.showerror("Login Failed", result)  # show error dialog
