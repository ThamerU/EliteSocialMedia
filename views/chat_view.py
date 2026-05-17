import tkinter as tk
from controllers import chat_controller
from views.constants import *

# ──────────────────────────────────────────────────────────────────────────────
# VIEW — Chat Window
#
# Opens as a separate popup window (tk.Toplevel) when the user clicks "Chat".
# Displays the conversation history and lets the user type new messages.
#
# Auto-refresh: every 3 seconds, the conversation reloads from Neo4j.
# This simulates a live chat without needing websockets or threads.
# ──────────────────────────────────────────────────────────────────────────────


class ChatView(tk.Toplevel):
    """
    tk.Toplevel creates a new independent window, separate from the main window.
    This is different from tk.Frame which is embedded inside an existing window.
    """

    def __init__(self, parent, current_user, friend_username):
        super().__init__(parent)
        self.current_user = current_user
        self.friend = friend_username
        self.title(f"Chat with {friend_username}")
        self.geometry("500x550")
        self.resizable(False, False)
        self.configure(bg=BG)
        self._build()
        self._load_history()  # show existing messages immediately on open
        self._poll()          # start the auto-refresh loop

    def _build(self):
        """
        Layout:
          - Blue header bar with friend's name
          - Scrollable text area showing the conversation
          - Input row at the bottom: text field + Send button
        """
        # Blue header
        header = tk.Frame(self, bg=BLUE)
        header.pack(fill="x")
        tk.Label(header, text=f"  {self.friend}", font=FONT_HEADING,
                 fg=WHITE, bg=BLUE).pack(side="left", pady=12)

        # ── Scrollable chat text area ─────────────────────────────────────────
        # tk.Text is a multi-line text widget. state="disabled" prevents the user
        # from typing directly into it — we control content programmatically.
        chat_frame = tk.Frame(self, bg=WHITE)
        chat_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.chat_box = tk.Text(
            chat_frame, font=FONT_NORMAL, state="disabled",
            bg=WHITE, fg=TEXT, relief="flat", wrap="word",
            spacing1=4, spacing3=4   # space before and after each line
        )
        scrollbar = tk.Scrollbar(chat_frame, command=self.chat_box.yview)
        self.chat_box.config(yscrollcommand=scrollbar.set)
        self.chat_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Text tags define styling for different message types
        # "me" — my messages shown in blue, right-aligned
        # "them" — their messages in dark text, left-aligned
        # "time" — timestamp centered in grey
        self.chat_box.tag_config("me",   foreground=BLUE,      justify="right")
        self.chat_box.tag_config("them", foreground=TEXT,      justify="left")
        self.chat_box.tag_config("time", foreground=TEXT_LIGHT, font=FONT_SMALL, justify="center")

        # ── Message input row ─────────────────────────────────────────────────
        input_frame = tk.Frame(self, bg=BG)
        input_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.msg_entry = tk.Entry(input_frame, font=FONT_NORMAL, relief="solid", bd=1)
        self.msg_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.msg_entry.bind("<Return>", lambda e: self._send())  # Enter key sends

        tk.Button(input_frame, text="Send", font=FONT_BTN,
                  bg=BLUE, fg=WHITE, relief="flat", cursor="hand2",
                  activebackground=BLUE_DARK,
                  command=self._send).pack(side="right", ipadx=16, ipady=6)

    def _load_history(self):
        """
        Fetches the full conversation from Neo4j and displays it in the text box.

        Steps:
          1. Enable the text widget (it's normally disabled to prevent user editing)
          2. Clear all existing text
          3. Insert each message with its timestamp and appropriate styling tag
          4. Disable the text widget again
          5. Scroll to the bottom so the latest message is visible

        Messages are formatted as:
          " 2026-05-17 14:23 "   ← timestamp (grey, centered)
          "You: Hello!"           ← my message (blue, right)
          "Sara: Hi there!"       ← their message (black, left)
        """
        messages = chat_controller.get_chat(self.current_user, self.friend)

        self.chat_box.config(state="normal")    # temporarily enable for editing
        self.chat_box.delete("1.0", tk.END)     # clear all content ("1.0" = line 1, char 0)

        for sender, content, ts in messages:
            time_str = str(ts)[:16] if ts else ""    # show only "YYYY-MM-DD HH:MM"
            self.chat_box.insert(tk.END, f" {time_str} \n", "time")

            if sender == self.current_user:
                self.chat_box.insert(tk.END, f"You: {content}\n\n", "me")
            else:
                self.chat_box.insert(tk.END, f"{sender}: {content}\n\n", "them")

        self.chat_box.config(state="disabled")  # re-disable to prevent user editing
        self.chat_box.see(tk.END)               # scroll to the latest message

    def _send(self):
        """
        Sends the typed message and immediately refreshes the conversation.
        chat_controller.send() validates the content before saving to Neo4j.
        """
        content = self.msg_entry.get()
        if chat_controller.send(self.current_user, self.friend, content):
            self.msg_entry.delete(0, tk.END)  # clear input field after sending
            self._load_history()              # reload to show the new message

    def _poll(self):
        """
        Auto-refresh mechanism — simulates live chat by polling Neo4j every 3 seconds.

        self.after(3000, self._poll) is tkinter's way of scheduling a function
        to run after 3000 milliseconds WITHOUT blocking the UI.
        (Using time.sleep() would freeze the window.)

        winfo_exists() checks if this window is still open before scheduling again —
        prevents errors if the user closes the chat window.
        """
        if self.winfo_exists():
            self._load_history()
            self.after(3000, self._poll)  # schedule next refresh in 3 seconds
