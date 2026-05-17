import tkinter as tk
from tkinter import messagebox
from controllers import profile_controller, friend_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Search People Screen (Feature 3)
#
# Lets the user type an interest or hobby, runs a Cypher query against Neo4j,
# and displays matching users as result cards.
# Each result card has an "Add Friend" button to send a friend request.
# ──────────────────────────────────────────────────────────────────────────────


class SearchView(tk.Frame):

    def __init__(self, parent, username):
        super().__init__(parent, bg=BG)
        self.username = username
        self._build()

    def _build(self):
        """Builds the search bar and the empty results container."""
        tk.Label(self, text="Search People", font=FONT_TITLE, fg=TEXT, bg=BG).pack(
            anchor="w", padx=30, pady=(30, 10)
        )

        # ── Search input bar ──────────────────────────────────────────────────
        search_card = tk.Frame(self, bg=WHITE)
        search_card.pack(fill="x", padx=30, pady=(0, 16))
        inner = tk.Frame(search_card, bg=WHITE)
        inner.pack(padx=16, pady=14)

        tk.Label(inner, text="Search by interest or hobby:",
                 font=FONT_NORMAL, fg=TEXT, bg=WHITE).pack(side="left", padx=(0, 10))

        self.search_entry = tk.Entry(inner, font=FONT_NORMAL, relief="solid",
                                      bd=1, width=24)
        self.search_entry.pack(side="left", ipady=7, padx=(0, 10))
        self.search_entry.bind("<Return>", lambda e: self._search())  # Enter triggers search

        tk.Button(inner, text="Search", font=FONT_BTN,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  command=self._search).pack(side="left", ipadx=14, ipady=5)

        # Results are dynamically added into this frame
        self.results_frame = tk.Frame(self, bg=BG)
        self.results_frame.pack(fill="both", expand=True, padx=30)

    def _search(self):
        """
        Runs the search query and displays results.

        Steps:
          1. Clear old results
          2. Call profile_controller.search_users() which queries Neo4j:
             MATCH (u:User) WHERE $val IN u.interests OR $val IN u.hobbies RETURN u
          3. Filter out the current user from results (you shouldn't appear in your own search)
          4. Display a card for each matching user
        """
        # Clear previous search results
        for w in self.results_frame.winfo_children():
            w.destroy()

        interest = self.search_entry.get().strip()
        if not interest:
            return  # do nothing if search box is empty

        results = profile_controller.search_users(interest)

        # Don't show the currently logged-in user in their own search results
        results = [u for u in results if u.get("username") != self.username]

        if not results:
            tk.Label(self.results_frame, text="No users found with that interest.",
                     font=FONT_NORMAL, fg=TEXT_LIGHT, bg=BG).pack(pady=20)
            return

        tk.Label(self.results_frame, text=f"{len(results)} result(s) found",
                 font=FONT_SMALL, fg=TEXT_LIGHT, bg=BG).pack(anchor="w", pady=(8, 4))

        for user_node in results:
            self._result_card(user_node)

    def _result_card(self, user_node):
        """
        Creates a card for one search result showing:
          - Username
          - Age, interests, and hobbies on one line
          - "Add Friend" button to send a request
        """
        name      = user_node.get("username",  "?")
        age       = user_node.get("age",        "N/A")
        interests = ", ".join(user_node.get("interests", []))
        hobbies   = ", ".join(user_node.get("hobbies",   []))

        card = tk.Frame(self.results_frame, bg=WHITE, relief="flat")
        card.pack(fill="x", pady=6)

        info = tk.Frame(card, bg=WHITE)
        info.pack(side="left", fill="x", expand=True, padx=16, pady=12)

        tk.Label(info, text=f"@{name}", font=FONT_HEADING, fg=TEXT, bg=WHITE).pack(anchor="w")
        tk.Label(info,
                 text=f"Age: {age}   Interests: {interests or 'N/A'}   Hobbies: {hobbies or 'N/A'}",
                 font=FONT_SMALL, fg=TEXT_LIGHT, bg=WHITE).pack(anchor="w")

        # Add Friend button sends a :FRIEND_REQUEST relationship to this user
        tk.Button(card, text="Add Friend", font=FONT_SMALL,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  command=lambda n=name: self._add(n)).pack(
            side="right", ipadx=12, ipady=5, padx=16, pady=12
        )

    def _add(self, target):
        """Sends a friend request to the selected search result user."""
        success, msg = friend_controller.send_request(self.username, target)
        if success:
            messagebox.showinfo("Sent", msg)
        else:
            messagebox.showerror("Error", msg)
