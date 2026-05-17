import tkinter as tk
from tkinter import messagebox, filedialog
from controllers import profile_controller
from views.constants import *

# PIL (Pillow) is optional — used only for displaying profile photos.
# If not installed, photos just won't show (no crash).
try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Profile Screen (Features 1 & 2)
#
# Shows the logged-in user's current attributes and lets them edit them.
# Layout: two columns inside a white card
#   LEFT  — profile photo area + "Change Photo" button
#   RIGHT — editable fields (age, hobbies, interests) + Save button
#
# On load, existing values are fetched from Neo4j and pre-filled in the fields.
# ──────────────────────────────────────────────────────────────────────────────


class ProfileView(tk.Frame):

    def __init__(self, parent, username):
        super().__init__(parent, bg=BG)
        self.username = username
        self.photo_path = ""  # path to newly chosen photo (empty = no change)
        self._build()

    def _build(self):
        """Builds the profile card with photo area and editable form fields."""
        # Page title
        header = tk.Frame(self, bg=BG)
        header.pack(fill="x", padx=30, pady=(30, 10))
        tk.Label(header, text="My Profile", font=FONT_TITLE, fg=TEXT, bg=BG).pack(side="left")

        # Main white card
        card = tk.Frame(self, bg=WHITE, relief="flat")
        card.pack(fill="both", expand=True, padx=30, pady=10)

        # ── Left column — photo ───────────────────────────────────────────────
        left = tk.Frame(card, bg=WHITE, width=200)
        left.pack(side="left", fill="y", padx=20, pady=20)
        left.pack_propagate(False)  # keep fixed width even without a photo

        # Photo placeholder — replaced with actual image if PIL is available
        self.photo_label = tk.Label(left, bg=HOVER, width=12, height=6,
                                     text="No Photo", font=FONT_SMALL, fg=TEXT_LIGHT)
        self.photo_label.pack(pady=(20, 8))

        tk.Button(left, text="Change Photo", font=FONT_SMALL,
                  bg=BG, fg=TEXT, relief="flat", cursor="hand2",
                  command=self._pick_photo).pack()

        # ── Right column — editable fields ────────────────────────────────────
        right = tk.Frame(card, bg=WHITE)
        right.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        # Username shown as a non-editable heading (can't change your username)
        tk.Label(right, text=f"@{self.username}", font=FONT_HEADING,
                 fg=BLUE, bg=WHITE).pack(anchor="w", pady=(10, 20))

        def row(parent, label):
            """Creates a label + entry in a horizontal row."""
            f = tk.Frame(parent, bg=WHITE)
            f.pack(fill="x", pady=6)
            tk.Label(f, text=label, font=FONT_NORMAL, fg=TEXT_LIGHT,
                     bg=WHITE, width=12, anchor="w").pack(side="left")
            e = tk.Entry(f, font=FONT_NORMAL, relief="solid", bd=1, fg=TEXT)
            e.pack(side="left", fill="x", expand=True, ipady=6)
            return e

        self.age_e       = row(right, "Age:")
        self.hobbies_e   = row(right, "Hobbies:")
        self.interests_e = row(right, "Interests:")

        tk.Button(right, text="Save Changes", font=FONT_BTN,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  activebackground=BLUE_DARK, activeforeground=WHITE,
                  command=self._save).pack(anchor="w", pady=(20, 0), ipadx=20, ipady=8)

        self._load_profile()  # pre-fill fields with current Neo4j data

    def _load_profile(self):
        """
        Fetches the user's node from Neo4j and populates the form fields.
        Called automatically when the screen loads so the user sees their current data.
        """
        user = profile_controller.get_profile(self.username)
        if not user:
            return

        # Pre-fill each entry field with the current value from Neo4j
        self.age_e.delete(0, tk.END)
        self.age_e.insert(0, user.get("age", ""))

        # hobbies and interests are stored as lists in Neo4j — join with ", " for display
        hobbies = user.get("hobbies", [])
        self.hobbies_e.delete(0, tk.END)
        self.hobbies_e.insert(0, ", ".join(hobbies) if hobbies else "")

        interests = user.get("interests", [])
        self.interests_e.delete(0, tk.END)
        self.interests_e.insert(0, ", ".join(interests) if interests else "")

        # Show photo if a path is stored and PIL is available
        photo = user.get("photo_path", "")
        if photo and PIL_AVAILABLE:
            self._display_photo(photo)

    def _pick_photo(self):
        """
        Opens a file browser dialog to choose a new profile photo.
        Saves the path and displays the image immediately if PIL is available.
        """
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg")]
        )
        if path:
            self.photo_path = path
            if PIL_AVAILABLE:
                self._display_photo(path)

    def _display_photo(self, path):
        """
        Loads and displays an image in the photo label using Pillow (PIL).
        Image is resized to 120x120 pixels for consistent display.

        self._img_ref keeps a reference to the PhotoImage object —
        without this, Python's garbage collector would delete it and
        the image would disappear (common tkinter gotcha).
        """
        try:
            img = Image.open(path).resize((120, 120))
            self._img_ref = ImageTk.PhotoImage(img)  # must keep reference!
            self.photo_label.config(image=self._img_ref, text="", width=120, height=120)
        except Exception:
            pass  # silently ignore broken image files

    def _save(self):
        """
        Reads the current form values and sends them to the controller to save.
        The controller converts comma-separated strings back into lists for Neo4j.
        """
        success, msg = profile_controller.update_profile(
            self.username,
            self.age_e.get().strip(),
            self.hobbies_e.get().strip(),
            self.interests_e.get().strip(),
            self.photo_path
        )
        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)
