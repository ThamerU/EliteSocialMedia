import tkinter as tk
from tkinter import messagebox
from controllers import friend_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Recommendations Screen (Feature 6 — People You May Know)
#
# Shows a list of suggested users based on mutual connections.
# The recommendation algorithm runs in friend_model.recommend_friends():
#   - Finds friends-of-friends (2-hop traversal in the graph)
#   - Sorts by number of mutual connections (most relevant first)
#   - Returns up to 5 suggestions
# ──────────────────────────────────────────────────────────────────────────────


class RecommendationsView(tk.Frame):

    def __init__(self, parent, username):
        super().__init__(parent, bg=BG)
        self.username = username
        self._build()

    def _build(self):
        """Builds the static header and the scrollable results container."""
        tk.Label(self, text="People You May Know", font=FONT_TITLE,
                 fg=TEXT, bg=BG).pack(anchor="w", padx=30, pady=(30, 4))
        tk.Label(self, text="Based on your mutual connections",
                 font=FONT_NORMAL, fg=TEXT_LIGHT, bg=BG).pack(anchor="w", padx=30, pady=(0, 16))

        self.list_frame = tk.Frame(self, bg=BG)
        self.list_frame.pack(fill="both", expand=True, padx=30)

        self._load()  # fetch and display recommendations

    def _load(self):
        """
        Fetches recommendations from the controller and renders them as cards.
        Also called after adding a friend to refresh the list.
        """
        # Clear existing recommendation cards before reloading
        for w in self.list_frame.winfo_children():
            w.destroy()

        results = friend_controller.get_recommendations(self.username)

        if not results:
            # No recommendations yet — needs mutual friends to work
            tk.Label(self.list_frame,
                     text="No recommendations yet. Add more friends to get suggestions!",
                     font=FONT_NORMAL, fg=TEXT_LIGHT, bg=BG).pack(pady=40)
            return

        for user_node, mutual_count in results:
            self._rec_card(user_node, mutual_count)

    def _rec_card(self, user_node, mutual_count):
        """
        Creates a card for one recommended user showing:
          - Their username
          - How many mutual friends they share with the current user
          - Their interests/hobbies (if any)
          - An "Add Friend" button
        """
        name      = user_node.get("username",  "?")
        interests = ", ".join(user_node.get("interests", []))
        hobbies   = ", ".join(user_node.get("hobbies",   []))

        card = tk.Frame(self.list_frame, bg=WHITE)
        card.pack(fill="x", pady=8)

        left = tk.Frame(card, bg=WHITE)
        left.pack(side="left", fill="x", expand=True, padx=16, pady=14)

        tk.Label(left, text=f"@{name}", font=FONT_HEADING, fg=TEXT, bg=WHITE).pack(anchor="w")

        # Mutual count shown in blue — the main signal of relevance
        tk.Label(left, text=f"{mutual_count} mutual friend(s)",
                 font=FONT_SMALL, fg=BLUE, bg=WHITE).pack(anchor="w")

        # Show interests or fall back to hobbies if no interests listed
        if interests or hobbies:
            tk.Label(left, text=f"Interests: {interests or hobbies}",
                     font=FONT_SMALL, fg=TEXT_LIGHT, bg=WHITE).pack(anchor="w")

        # "Add Friend" sends a FRIEND_REQUEST relationship to this user
        tk.Button(card, text="Add Friend", font=FONT_SMALL,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  command=lambda n=name: self._add(n)).pack(
            side="right", ipadx=14, ipady=5, padx=16
        )

    def _add(self, target):
        """
        Sends a friend request to the recommended user.
        On success, reloads the recommendations list (the added person disappears).
        """
        success, msg = friend_controller.send_request(self.username, target)
        if success:
            messagebox.showinfo("Sent", msg)
            self._load()  # refresh list — the added person should no longer appear
        else:
            messagebox.showerror("Error", msg)
