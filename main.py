import tkinter as tk
from tkinter import messagebox


class App:
    """
    The root application class — created once when the program starts.

    Responsibilities:
      - Creates the single tkinter window (root)
      - Manages which screen (frame) is currently visible
      - Provides navigation methods that views call to switch screens
      - Holds the currently logged-in username (self.current_user)

    Navigation pattern:
      Each screen is a tk.Frame subclass. When the user navigates,
      _swap() destroys the current frame and creates a new one.
      Only one screen is visible at a time.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Elite Social Media")
        self.root.geometry("1100x720")       # initial window size in pixels
        self.root.resizable(True, True)      # user can resize the window
        self.root.configure(bg="#f0f2f5")    # light grey background color

        self.current_user = None             # username of the logged-in user (None = not logged in)
        self.current_frame = None            # reference to the active screen widget

        self._check_db()                     # try connecting to Neo4j before showing UI
        self.show_login()                    # start with the login screen

    def _check_db(self):
        """
        Tests the Neo4j connection at startup.
        If Neo4j is not running, shows an error popup instead of crashing silently.
        """
        try:
            from database.connection import DB
            DB.get()
        except Exception as e:
            messagebox.showerror(
                "Database Connection Error",
                f"Could not connect to Neo4j.\n\n"
                f"Make sure Neo4j Desktop is running and check the\n"
                f"password in database/connection.py\n\n{e}"
            )

    def _swap(self, frame_class, **kwargs):
        """
        Replaces the current screen with a new one.

        1. Destroys the old frame and all its child widgets (prevents memory leaks)
        2. Instantiates the new frame class, passing 'self' (the App) so screens
           can call navigation methods like self.app.show_home()
        3. Packs the new frame to fill the entire window
        """
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = frame_class(self.root, self, **kwargs)
        self.current_frame.pack(fill=tk.BOTH, expand=True)

    def show_login(self):
        """Navigate to the login screen."""
        from views.login_view import LoginView
        self._swap(LoginView)

    def show_register(self):
        """Navigate to the registration screen."""
        from views.register_view import RegisterView
        self._swap(RegisterView)

    def show_home(self, username):
        """
        Navigate to the main home screen after successful login.
        Stores the username so all screens know who is logged in.
        """
        self.current_user = username
        from views.home_view import HomeView
        self._swap(HomeView, username=username)

    def logout(self):
        """Clears the current user session and returns to the login screen."""
        self.current_user = None
        self.show_login()


if __name__ == "__main__":
    # Entry point — only runs when the file is executed directly (not imported)
    root = tk.Tk()          # create the main tkinter window
    app = App(root)         # initialize our application wrapper
    root.mainloop()         # start the event loop — listens for user input forever
