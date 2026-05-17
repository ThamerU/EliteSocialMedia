from models import user_model

# ──────────────────────────────────────────────────────────────────────────────
# CONTROLLER — Authentication
# Handles the business logic for logging in and registering.
# Sits between the View (login/register screens) and the Model (user_model).
# The View never touches the database directly — it always goes through here.
# ──────────────────────────────────────────────────────────────────────────────


def login(username, password):
    """
    Validates login credentials.

    Steps:
      1. Check that neither field is empty (basic validation)
      2. Fetch the User node from Neo4j by username
      3. Compare the stored password with the entered password

    Returns a tuple: (success: bool, result: user_node or error_message)
    The View unpacks this tuple to decide what to show the user.
    """
    if not username or not password:
        return False, "Please fill in all fields"

    user = user_model.get_user(username)

    # user["password"] accesses the Neo4j node property like a dictionary
    if user and user["password"] == password:
        return True, user

    return False, "Invalid username or password"


def register(username, password, age, hobbies_str, interests_str, photo_path=""):
    """
    Validates and creates a new user account.

    Steps:
      1. Ensure username and password are not empty
      2. Check the username isn't already taken in Neo4j
      3. Parse hobbies and interests from comma-separated strings into lists
         e.g. "gaming, hiking, coding" → ["gaming", "hiking", "coding"]
      4. Call user_model to create the Neo4j node

    The .strip() removes leading/trailing spaces so "  gaming  " becomes "gaming".
    The list comprehension filters out empty strings from double commas.

    Returns a tuple: (success: bool, message: str)
    """
    if not username or not password:
        return False, "Username and password are required"

    if user_model.username_exists(username):
        return False, "Username already taken"

    # Parse comma-separated strings into clean lists
    hobbies   = [h.strip() for h in hobbies_str.split(",")   if h.strip()]
    interests = [i.strip() for i in interests_str.split(",") if i.strip()]

    user_model.create_user(username, password, age, hobbies, interests, photo_path)
    return True, "Account created successfully!"
