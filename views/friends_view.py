import tkinter as tk
from tkinter import messagebox, simpledialog
from controllers import friend_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Friends Screen
#
# Displays two tabs using radio buttons:
#   "My Friends"       — list of accepted connections with a Chat button
#   "Pending Requests" — incoming requests with Accept/Decline buttons
#
# Also has an "Add friend" input bar at the top to send new requests.
# ──────────────────────────────────────────────────────────────────────────────


class FriendsView(tk.Frame):

    def __init__(self, parent, username):
        super().__init__(parent, bg=BG)
        self.username = username
        self._build()

    def _build(self):
        """Builds the static parts of the screen (header, add-friend bar, tabs, scroll area)."""
        tk.Label(self, text="Friends", font=FONT_TITLE, fg=TEXT, bg=BG).pack(
            anchor="w", padx=30, pady=(30, 10)
        )

        # ── Add friend input bar ──────────────────────────────────────────────
        add_frame = tk.Frame(self, bg=WHITE, relief="flat")
        add_frame.pack(fill="x", padx=30, pady=(0, 16))
        inner = tk.Frame(add_frame, bg=WHITE)
        inner.pack(padx=16, pady=12)

        tk.Label(inner, text="Add by username:", font=FONT_NORMAL,
                 fg=TEXT, bg=WHITE).pack(side="left", padx=(0, 8))
        self.add_entry = tk.Entry(inner, font=FONT_NORMAL, relief="solid",
                                   bd=1, width=20)
        self.add_entry.pack(side="left", ipady=6, padx=(0, 8))
        tk.Button(inner, text="Send Request", font=FONT_NORMAL,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  command=self._send_request).pack(side="left", ipadx=10, ipady=4)

        # ── Tab selector using Radio Buttons ─────────────────────────────────
        # tk.StringVar holds the selected tab value ("friends" or "pending")
        # When the user clicks a radio button, tab_var changes and _refresh() is called
        tab_frame = tk.Frame(self, bg=BG)
        tab_frame.pack(fill="x", padx=30)
        self.tab_var = tk.StringVar(value="friends")  # default to "My Friends" tab
        for text, val in [("My Friends", "friends"), ("Pending Requests", "pending")]:
            tk.Radiobutton(
                tab_frame, text=text, variable=self.tab_var, value=val,
                font=FONT_NORMAL, bg=BG, fg=TEXT, selectcolor=BG,
                activebackground=BG, cursor="hand2",
                command=self._refresh   # called whenever tab selection changes
            ).pack(side="left", padx=(0, 20))

        # ── Scrollable list area ──────────────────────────────────────────────
        # Using Canvas + Scrollbar because tkinter Frame doesn't natively scroll.
        # Pattern: place a Frame inside a Canvas window, bind Configure to update scroll region.
        container = tk.Frame(self, bg=WHITE)
        container.pack(fill="both", expand=True, padx=30, pady=10)

        canvas = tk.Canvas(container, bg=WHITE, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.list_frame = tk.Frame(canvas, bg=WHITE)  # content goes into this frame

        # When list_frame changes size, update the Canvas scroll region
        self.list_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.list_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._refresh()  # load the initial content

    def _refresh(self):
        """
        Clears and reloads the list area based on the currently selected tab.
        Called when the user switches tabs or after accepting/rejecting a request.
        """
        for w in self.list_frame.winfo_children():
            w.destroy()  # remove all existing rows

        if self.tab_var.get() == "friends":
            self._show_friends()
        else:
            self._show_pending()

    def _show_friends(self):
        """Populates the list with each friend and a Chat button."""
        friends = friend_controller.get_friends(self.username)
        if not friends:
            tk.Label(self.list_frame, text="No friends yet. Start adding some!",
                     font=FONT_NORMAL, fg=TEXT_LIGHT, bg=WHITE).pack(pady=30)
            return

        for friend_node, rel_type in friends:
            self._friend_row(friend_node, rel_type)

    def _friend_row(self, friend_node, rel_type):
        """
        Creates one row for a single friend, showing:
          - Their username
          - Their relationship type in brackets [FRIEND], [BROTHER], etc.
          - A "Chat" button on the right
        """
        row = tk.Frame(self.list_frame, bg=WHITE)
        row.pack(fill="x", padx=16, pady=6)
        tk.Frame(row, bg=BORDER, height=1).pack(fill="x")  # thin separator line
        inner = tk.Frame(row, bg=WHITE)
        inner.pack(fill="x", pady=8)

        name = friend_node.get("username", "?")
        tk.Label(inner, text=name, font=FONT_HEADING, fg=TEXT, bg=WHITE).pack(side="left")
        tk.Label(inner, text=f"  [{rel_type}]", font=FONT_SMALL,
                 fg=TEXT_LIGHT, bg=WHITE).pack(side="left")

        # Lambda captures the current value of 'name' — without n=name,
        # all buttons would use the last value of 'name' from the loop
        tk.Button(inner, text="Chat", font=FONT_NORMAL,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  command=lambda n=name: self._open_chat(n)).pack(side="right", ipadx=12, ipady=4)

    def _show_pending(self):
        """Populates the list with incoming friend requests (Accept / Decline buttons)."""
        requests = friend_controller.get_pending(self.username)
        if not requests:
            tk.Label(self.list_frame, text="No pending requests",
                     font=FONT_NORMAL, fg=TEXT_LIGHT, bg=WHITE).pack(pady=30)
            return

        for sender_node in requests:
            self._request_row(sender_node)

    def _request_row(self, sender_node):
        """Creates one row for a pending request with Accept and Decline buttons."""
        sender = sender_node.get("username", "?")
        row = tk.Frame(self.list_frame, bg=WHITE)
        row.pack(fill="x", padx=16, pady=8)
        tk.Label(row, text=f"{sender} wants to connect", font=FONT_NORMAL,
                 fg=TEXT, bg=WHITE).pack(side="left")

        # Decline button — red-ish hover, just removes the request
        tk.Button(row, text="Decline", font=FONT_SMALL,
                  bg=HOVER, fg=TEXT, relief="flat", cursor="hand2",
                  command=lambda s=sender: self._reject(s)).pack(side="right", ipadx=8, ipady=3)

        # Accept button — green, prompts for relationship type before accepting
        tk.Button(row, text="Accept", font=FONT_SMALL,
                  bg=GREEN, fg=WHITE, relief="flat", cursor="hand2",
                  command=lambda s=sender: self._accept(s)).pack(side="right", ipadx=8, ipady=3, padx=(0, 6))

    def _send_request(self):
        """Reads the username from the input, calls the controller, shows result."""
        target = self.add_entry.get().strip()
        if not target:
            return
        success, msg = friend_controller.send_request(self.username, target)
        if success:
            messagebox.showinfo("Sent", msg)
            self.add_entry.delete(0, tk.END)  # clear the input field after sending
        else:
            messagebox.showerror("Error", msg)

    def _accept(self, sender):
        """
        Asks the user to choose a relationship type via a simple dialog popup,
        then calls the controller to accept the request with that type.
        simpledialog.askstring() opens a small input dialog and waits for response.
        """
        rel_type = simpledialog.askstring(
            "Relationship Type",
            f"What is your relationship with {sender}?\n(Friend / Brother / Coworker)",
            initialvalue="Friend"
        )
        if rel_type:
            friend_controller.accept(sender, self.username, rel_type)
            self._refresh()  # reload the list to reflect the change

    def _reject(self, sender):
        """Calls the controller to delete the pending request, then refreshes the list."""
        friend_controller.reject(sender, self.username)
        self._refresh()

    def _open_chat(self, friend_username):
        """
        Opens the chat window for this friend.
        ChatView is a tk.Toplevel — it creates a NEW separate window (popup),
        not a sub-frame. This is intentional so the chat stays open while
        the user continues browsing their friends list.
        """
        from views.chat_view import ChatView
        ChatView(self, self.username, friend_username)
