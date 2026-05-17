from models import user_model

# ──────────────────────────────────────────────────────────────────────────────
# CONTROLLER — Profile
# Handles profile retrieval, updates, and user search.
# Bridges profile_view.py and search_view.py with user_model.py.
# ──────────────────────────────────────────────────────────────────────────────


def get_profile(username):
    """
    Fetches and returns the User node for the given username.
    The returned node behaves like a dictionary — view code accesses
    properties with node["age"], node["hobbies"], etc.
    """
    return user_model.get_user(username)


def update_profile(username, age, hobbies_str, interests_str, photo_path=""):
    """
    Parses the raw form strings and calls the model to update the user node.

    The View passes hobbies and interests as comma-separated strings
    (that's how the text entry field works). This controller converts them
    to proper Python lists before saving to Neo4j.

    Returns a tuple: (success: bool, message: str)
    """
    # Convert "hiking, gaming, coding" → ["hiking", "gaming", "coding"]
    hobbies   = [h.strip() for h in hobbies_str.split(",")   if h.strip()]
    interests = [i.strip() for i in interests_str.split(",") if i.strip()]

    success = user_model.update_user(username, age, hobbies, interests, photo_path)
    return success, "Profile updated!" if success else "Update failed"


def search_users(interest):
    """
    Searches the graph for users matching an interest or hobby.
    Returns an empty list if the search term is blank.
    """
    if not interest.strip():
        return []
    return user_model.search_by_interest(interest.strip())
