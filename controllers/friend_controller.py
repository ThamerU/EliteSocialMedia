from models import friend_model

# ──────────────────────────────────────────────────────────────────────────────
# CONTROLLER — Friends
# Orchestrates all friend-related actions: sending requests, accepting,
# rejecting, listing friends, and getting recommendations.
# The View calls these functions; this controller calls friend_model.
# ──────────────────────────────────────────────────────────────────────────────


def send_request(from_user, to_user):
    """
    Sends a friend request after a basic self-check.
    Returns (success, message) from the model.
    """
    # Prevent users from sending a request to themselves
    if from_user == to_user:
        return False, "You cannot add yourself"
    return friend_model.send_friend_request(from_user, to_user)


def get_pending(username):
    """
    Returns all User nodes who have sent a pending request to this user.
    Displayed in the "Pending Requests" tab of the Friends screen.
    """
    return friend_model.get_pending_requests(username)


def accept(from_user, current_user, rel_type):
    """
    Accepts an incoming friend request and assigns the chosen relationship type.
    from_user   — the person who sent the request
    current_user — the person accepting it
    rel_type    — "FRIEND", "BROTHER", or "COWORKER" (chosen via dialog)
    """
    friend_model.accept_friend_request(from_user, current_user, rel_type)


def reject(from_user, current_user):
    """
    Rejects an incoming friend request by deleting the :FRIEND_REQUEST relationship.
    """
    friend_model.reject_friend_request(from_user, current_user)


def get_friends(username):
    """
    Returns the user's friend list as a list of (node, relationship_type) tuples.
    Used by the Friends screen to display each friend with their relationship label.
    """
    return friend_model.get_friends(username)


def get_recommendations(username):
    """
    Returns a list of (suggested_user_node, mutual_count) tuples.
    These are friends-of-friends — people the user might know.
    Used by the Recommendations screen (Feature 6).
    """
    return friend_model.recommend_friends(username)
