from models import message_model

# ──────────────────────────────────────────────────────────────────────────────
# CONTROLLER — Chat
# Handles sending and retrieving chat messages.
# The ChatView calls these functions; they delegate to message_model.
# ──────────────────────────────────────────────────────────────────────────────


def send(sender, receiver, content):
    """
    Sends a message after validating it's not empty.
    .strip() removes spaces/newlines — a message of only spaces is rejected.
    Returns True if sent successfully, False if the message was blank.
    """
    if not content.strip():
        return False
    message_model.send_message(sender, receiver, content.strip())
    return True


def get_chat(user1, user2):
    """
    Retrieves the full conversation history between two users.
    Returns a list of (sender_username, content, timestamp) tuples,
    sorted chronologically (oldest first) by the model.
    """
    return message_model.get_conversation(user1, user2)
