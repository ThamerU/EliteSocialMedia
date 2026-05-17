import tkinter as tk
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Home Screen (Main Navigation Hub)
#
# This is the screen the user sees after logging in.
# It uses a two-column layout:
#   LEFT  — a fixed-width sidebar with navigation buttons
#   RIGHT — a dynamic content area that swaps between different sub-views
#
# Each sidebar button calls a _show_*() method that loads the corresponding
# view into the content area. Only ONE content view is active at a time.
# ──────────────────────────────────────────────────────────────────────────────


class HomeView(tk.Frame):

    def __init__(self, parent, app, username):
        """
        username — the currently logged-in user's username, passed from App.show_home()
        """
        super().__init__(parent, bg=BG)
        self.app = app
        self.username = username
        self.active_btn = None       # tracks which sidebar button is highlighted
        self.content_frame = None    # the currently displayed content panel

        self._build()
        self._show_profile()         # default to Profile tab on first load

    def _build(self):
        """
        Creates the two-column layout:
          - Sidebar (LEFT, fixed 220px wide, white background)
          - Content area (RIGHT, expands to fill remaining space)
        """
        # ── Sidebar ──────────────────────────────────────────────────────────
        sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)  # prevent sidebar from shrinking to fit content

        # App logo and current username shown at top of sidebar
        tk.Label(sidebar, text="Elite", font=("Helvetica", 20, "bold"),
                 fg=BLUE, bg=SIDEBAR_BG).pack(pady=(30, 2))
        tk.Label(sidebar, text=f"@{self.username}", font=FONT_SMALL,
                 fg=TEXT_LIGHT, bg=SIDEBAR_BG).pack(pady=(0, 20))

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=20, pady=10)

        # Navigation items: (label, handler function)
        self.sidebar_buttons = {}
        nav_items = [
            ("Profile",         self._show_profile),
            ("Friends",         self._show_friends),
            ("Search People",   self._show_search),
            ("Recommendations", self._show_recommendations),
            ("Statistics",      self._show_stats),
        ]

        # Create a button for each nav item
        for label, cmd in nav_items:
            btn = tk.Button(
                sidebar, text=label, font=FONT_NORMAL,
                bg=SIDEBAR_BG, fg=TEXT, relief="flat", anchor="w",
                cursor="hand2", padx=20,
                activebackground=HOVER,
                # lambda captures both cmd and label so each button calls the right function
                command=lambda c=cmd, b=label: self._nav_click(c, b)
            )
            btn.pack(fill="x", ipady=10)
            self.sidebar_buttons[label] = btn   # store reference to update highlight

        tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=20, pady=10)

        # Logout button at the bottom — red text to stand out
        tk.Button(sidebar, text="Logout", font=FONT_NORMAL,
                  bg=SIDEBAR_BG, fg=RED, relief="flat", anchor="w",
                  cursor="hand2", padx=20,
                  command=self.app.logout).pack(fill="x", ipady=10)

        # ── Content Area ─────────────────────────────────────────────────────
        # This frame expands to fill the right side of the window
        self.content_area = tk.Frame(self, bg=BG)
        self.content_area.pack(side="left", fill="both", expand=True)

    def _nav_click(self, cmd, label):
        """
        Called when any sidebar button is clicked.
        Resets all button highlights, then highlights the clicked one,
        then runs the navigation command.
        """
        # Reset all buttons to default look
        for lbl, btn in self.sidebar_buttons.items():
            btn.config(bg=SIDEBAR_BG, fg=TEXT)

        # Highlight the active button with blue text and hover background
        self.sidebar_buttons[label].config(bg=HOVER, fg=BLUE)
        cmd()   # execute the corresponding _show_*() method

    def _clear_content(self):
        """Destroys the current content panel to make room for the new one."""
        if self.content_frame:
            self.content_frame.destroy()

    def _show_profile(self):
        self._clear_content()
        from views.profile_view import ProfileView
        self.content_frame = ProfileView(self.content_area, self.username)
        self.content_frame.pack(fill="both", expand=True)
        self._nav_click(self._show_profile, "Profile")  # highlight the button

    def _show_friends(self):
        self._clear_content()
        from views.friends_view import FriendsView
        self.content_frame = FriendsView(self.content_area, self.username)
        self.content_frame.pack(fill="both", expand=True)

    def _show_search(self):
        self._clear_content()
        from views.search_view import SearchView
        self.content_frame = SearchView(self.content_area, self.username)
        self.content_frame.pack(fill="both", expand=True)

    def _show_recommendations(self):
        self._clear_content()
        from views.recommendations_view import RecommendationsView
        self.content_frame = RecommendationsView(self.content_area, self.username)
        self.content_frame.pack(fill="both", expand=True)

    def _show_stats(self):
        self._clear_content()
        from views.stats_view import StatsView
        self.content_frame = StatsView(self.content_area, self.username)
        self.content_frame.pack(fill="both", expand=True)
