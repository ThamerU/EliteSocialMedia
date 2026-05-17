import tkinter as tk
from tkinter import messagebox, filedialog
from controllers import auth_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Register Screen (Feature 1)
#
# Collects all information needed to create a new user account:
#   - Username and password (required)
#   - Age, hobbies, interests (optional)
#   - Profile photo (optional, selected from file system)
#
# On submit, sends data to auth_controller.register() which validates
# and creates the user node in Neo4j.
# ──────────────────────────────────────────────────────────────────────────────


class RegisterView(tk.Frame):

    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.photo_path = ""  # will hold the chosen file path, empty means no photo
        self._build()

    def _build(self):
        """Builds the registration form card centered on screen."""
        card = tk.Frame(self, bg=WHITE)
        card.place(relx=0.5, rely=0.5, anchor="center", width=460, height=600)

        tk.Label(card, text="Create Account", font=FONT_TITLE,
                 fg=BLUE, bg=WHITE).pack(pady=(30, 20))

        fields_frame = tk.Frame(card, bg=WHITE)
        fields_frame.pack(fill="x", padx=40)

        def labeled_entry(parent, label, show=None):
            """
            Helper function — creates a label + entry pair.
            Defined inside _build() so it can access 'parent' via closure.
            show="*" makes the entry hide characters (for password field).
            """
            tk.Label(parent, text=label, font=FONT_NORMAL, fg=TEXT,
                     bg=WHITE, anchor="w").pack(fill="x")
            e = tk.Entry(parent, font=FONT_NORMAL, relief="solid", bd=1,
                         fg=TEXT, show=show or "")
            e.pack(fill="x", ipady=7, pady=(3, 12))
            return e

        # Form fields — starred fields are required
        self.username_e  = labeled_entry(fields_frame, "Username *")
        self.password_e  = labeled_entry(fields_frame, "Password *", show="*")
        self.age_e       = labeled_entry(fields_frame, "Age")
        self.hobbies_e   = labeled_entry(fields_frame, "Hobbies (comma-separated)")
        self.interests_e = labeled_entry(fields_frame, "Interests (comma-separated)")

        # ── Photo selector ────────────────────────────────────────────────────
        # Shows filename after selection; Browse opens a file dialog
        photo_frame = tk.Frame(fields_frame, bg=WHITE)
        photo_frame.pack(fill="x", pady=(0, 12))
        self.photo_label = tk.Label(photo_frame, text="No photo selected",
                                     font=FONT_SMALL, fg=TEXT_LIGHT, bg=WHITE)
        self.photo_label.pack(side="left")
        tk.Button(photo_frame, text="Browse", font=FONT_SMALL,
                  bg=HOVER, fg=TEXT, relief="flat", cursor="hand2",
                  command=self._pick_photo).pack(side="right")

        # ── Action buttons ────────────────────────────────────────────────────
        btn_frame = tk.Frame(card, bg=WHITE)
        btn_frame.pack(fill="x", padx=40, pady=(10, 0))

        tk.Button(btn_frame, text="Register", font=FONT_BTN,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  activebackground=BLUE_DARK, activeforeground=WHITE,
                  command=self._register).pack(fill="x", ipady=10)

        tk.Button(btn_frame, text="Back to Login", font=FONT_NORMAL,
                  bg=WHITE, fg=TEXT_LIGHT, relief="flat", cursor="hand2",
                  command=self.app.show_login).pack(pady=(10, 0))

    def _pick_photo(self):
        """
        Opens a file dialog so the user can choose a photo.
        filedialog.askopenfilename() blocks until the user picks a file or cancels.
        The chosen path is stored and the filename (up to 30 chars) is shown.
        """
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif")]
        )
        if path:
            self.photo_path = path
            # Show only the filename (last component of the path), trimmed to 30 chars
            name = path.split("/")[-1]
            self.photo_label.config(text=name[:30])

    def _register(self):
        """
        Collects form values, sends them to the controller, and handles the response.

        The controller validates (non-empty, unique username) and
        calls user_model.create_user() to write the node to Neo4j.
        On success, navigates back to login so the user can sign in.
        """
        success, msg = auth_controller.register(
            self.username_e.get().strip(),
            self.password_e.get().strip(),
            self.age_e.get().strip(),
            self.hobbies_e.get().strip(),
            self.interests_e.get().strip(),
            self.photo_path
        )
        if success:
            messagebox.showinfo("Success", msg)
            self.app.show_login()    # go back to login after successful registration
        else:
            messagebox.showerror("Error", msg)
