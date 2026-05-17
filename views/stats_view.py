import tkinter as tk
from models import friend_model, message_model
from controllers import profile_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Statistics Screen (Feature 7)
#
# Displays a dashboard of statistics about the logged-in user's activity.
# All data is fetched from Neo4j via the model layer.
#
# Sections:
#   1. A 3-column grid of stat cards (number + label)
#   2. A relationship breakdown with visual bar charts
#   3. The user's stored IP address
# ──────────────────────────────────────────────────────────────────────────────


class StatsView(tk.Frame):

    def __init__(self, parent, username):
        super().__init__(parent, bg=BG)
        self.username = username
        self._build()

    def _build(self):
        """Gathers all stats then builds the UI."""
        tk.Label(self, text="Profile Statistics", font=FONT_TITLE,
                 fg=TEXT, bg=BG).pack(anchor="w", padx=30, pady=(30, 20))

        stats = self._gather_stats()  # fetch all numbers from Neo4j

        # ── Stat cards grid ───────────────────────────────────────────────────
        # Each card shows one big number (colored) and a label below it.
        # Arranged in a 3-column grid using .grid() layout manager.
        grid = tk.Frame(self, bg=BG)
        grid.pack(fill="both", expand=True, padx=30)

        cards = [
            ("Total Friends",     str(stats["friends"]),  BLUE),
            ("Messages Sent",     str(stats["sent"]),     GREEN),
            ("Messages Received", str(stats["received"]), "#8e44ad"),   # purple
            ("Hobbies",           str(stats["hobbies"]),  "#e67e22"),   # orange
            ("Interests",         str(stats["interests"]), "#16a085"),  # teal
            ("Account Age",       stats["created"],        TEXT_LIGHT),
        ]

        for i, (label, value, color) in enumerate(cards):
            col = i % 3    # 0, 1, 2, 0, 1, 2 — wraps to 3 columns
            row = i // 3   # 0, 0, 0, 1, 1, 1 — second row after 3 cards
            self._stat_card(grid, label, value, color, row, col)

        # ── Relationship breakdown bar chart ──────────────────────────────────
        breakdown = stats["breakdown"]
        if breakdown:
            tk.Label(self, text="Relationship Breakdown", font=FONT_HEADING,
                     fg=TEXT, bg=BG).pack(anchor="w", padx=30, pady=(20, 8))

            for rel_type, count in breakdown.items():
                row_f = tk.Frame(self, bg=WHITE)
                row_f.pack(fill="x", padx=30, pady=3)

                # Relationship type label (left side)
                tk.Label(row_f, text=rel_type, font=FONT_NORMAL,
                         fg=TEXT, bg=WHITE, width=12, anchor="w").pack(side="left", padx=16, pady=8)

                # Visual bar — a grey background frame with a blue fill frame on top
                bar_bg = tk.Frame(row_f, bg=BORDER, height=12, width=300)
                bar_bg.pack(side="left", padx=(0, 16))
                bar_bg.pack_propagate(False)  # keep fixed size

                # Scale fill width proportionally to the maximum value
                max_val = max(breakdown.values()) or 1
                fill_w = int((count / max_val) * 280)  # 280px = max bar width
                tk.Frame(bar_bg, bg=BLUE, width=fill_w, height=12).place(x=0, y=0)

                # Count number (right of bar)
                tk.Label(row_f, text=str(count), font=FONT_NORMAL,
                         fg=TEXT_LIGHT, bg=WHITE).pack(side="left")

        # ── IP address display ─────────────────────────────────────────────────
        # The IP was captured at registration using socket.gethostbyname()
        # and stored as a property on the User node in Neo4j.
        user = profile_controller.get_profile(self.username)
        if user:
            ip = user.get("ip_address", "N/A")
            ip_frame = tk.Frame(self, bg=BG)
            ip_frame.pack(anchor="w", padx=30, pady=(16, 0))
            tk.Label(ip_frame, text="Your IP Address:  ", font=FONT_NORMAL,
                     fg=TEXT_LIGHT, bg=BG).pack(side="left")
            tk.Label(ip_frame, text=ip, font=("Courier", 11),
                     fg=TEXT, bg=BG).pack(side="left")  # monospace font for IP

    def _stat_card(self, parent, label, value, color, row, col):
        """
        Creates a single white stat card placed in the grid at (row, col).
        The value is displayed large and in color; the label is smaller and grey.
        columnconfigure weight=1 makes all 3 columns equal width.
        """
        card = tk.Frame(parent, bg=WHITE, relief="flat")
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        parent.columnconfigure(col, weight=1)  # equal width columns

        tk.Label(card, text=value, font=("Helvetica", 28, "bold"),
                 fg=color, bg=WHITE).pack(pady=(20, 4))
        tk.Label(card, text=label, font=FONT_NORMAL,
                 fg=TEXT_LIGHT, bg=WHITE).pack(pady=(0, 20))

    def _gather_stats(self):
        """
        Fetches all statistics from Neo4j by calling model functions.
        Returns a single dictionary with all the numbers the UI needs.

        Each model call runs a separate Cypher query against Neo4j.
        """
        user = profile_controller.get_profile(self.username)

        # Count list lengths from node properties
        hobbies   = len(list(user.get("hobbies",   []))) if user else 0
        interests = len(list(user.get("interests", []))) if user else 0
        created   = str(user.get("created_at", "N/A"))[:10] if user else "N/A"  # show date only

        return {
            "friends":   friend_model.get_friend_count(self.username),       # COUNT query
            "sent":      message_model.get_sent_count(self.username),         # COUNT outgoing
            "received":  message_model.get_received_count(self.username),     # COUNT incoming
            "hobbies":   hobbies,
            "interests": interests,
            "created":   created,
            "breakdown": friend_model.get_relationship_stats(self.username),  # GROUP BY type
        }
