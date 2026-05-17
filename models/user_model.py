import socket
from datetime import datetime
from py2neo import Node
from database.connection import DB

# ──────────────────────────────────────────────────────────────────────────────
# MODEL — User
# Responsible for all database operations related to User nodes in Neo4j.
# Each function sends a Cypher query to the graph and returns Python objects.
# ──────────────────────────────────────────────────────────────────────────────


def create_user(username, password, age="", hobbies=None, interests=None, photo_path=""):
    """
    Creates a new User node in the Neo4j graph database.

    Parameters:
        username    — unique identifier for the user
        password    — stored as plain text (simple project scope)
        age         — stored as a string
        hobbies     — list, e.g. ["hiking", "gaming"]
        interests   — list, e.g. ["AI", "tech"]
        photo_path  — absolute path to profile photo on disk

    The IP address is captured automatically from the machine's hostname.
    socket.gethostbyname(socket.gethostname()) resolves the local machine's IP.
    If that fails (e.g. no network), defaults to 127.0.0.1 (loopback).

    py2neo Node() creates a node object in Python, then graph.create() sends
    it to Neo4j as a Cypher CREATE statement.
    """
    graph = DB.get()

    # Capture the user's IP address at registration time (Feature 5 requirement)
    try:
        ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        ip = "127.0.0.1"

    # Build the Neo4j node — "User" is the node label (like a table name in SQL)
    user = Node(
        "User",
        username=username,
        password=password,
        age=age,
        hobbies=hobbies or [],       # default to empty list if None passed
        interests=interests or [],
        ip_address=ip,
        photo_path=photo_path,
        created_at=str(datetime.now())
    )

    # graph.create() sends: CREATE (:User {username:..., password:..., ...}) to Neo4j
    graph.create(user)
    return user


def get_user(username):
    """
    Finds and returns a single User node by username.

    db.nodes.match("User", username=username) is the py2neo OGM (Object Graph Mapper)
    way of running: MATCH (u:User {username: $username}) RETURN u
    .first() on the NodeMatcher returns the first result or None if not found.
    """
    return DB.get().nodes.match("User", username=username).first()


def username_exists(username):
    """Returns True if a user with this username already exists in the graph."""
    return get_user(username) is not None


def update_user(username, age, hobbies, interests, photo_path=""):
    """
    Updates an existing user's attributes in Neo4j.

    1. Fetch the node from Neo4j into a Python object.
    2. Modify the Python object's properties directly (dict-like access).
    3. graph.push(node) syncs the changes back to Neo4j.
       Cypher equivalent: MATCH (u:User {username:$u}) SET u.age=$age, u.hobbies=$h ...
    """
    graph = DB.get()
    user = get_user(username)
    if not user:
        return False

    user["age"] = age
    user["hobbies"] = hobbies
    user["interests"] = interests
    if photo_path:                  # only update photo if a new one was chosen
        user["photo_path"] = photo_path

    graph.push(user)                # write changes back to the database
    return True


def search_by_interest(interest):
    """
    Searches for all users who have a given word in either their interests OR hobbies.

    Cypher query:
        MATCH (u:User)
        WHERE $val IN u.interests OR $val IN u.hobbies
        RETURN u

    $val is a parameterized value — Neo4j substitutes it safely, preventing injection.
    The IN operator checks if the value exists inside a list property.

    Returns a list of Node objects (one per matching user).
    """
    cursor = DB.get().run(
        "MATCH (u:User) WHERE $val IN u.interests OR $val IN u.hobbies RETURN u",
        val=interest
    )
    # cursor is iterable — each record has a "u" key containing the User node
    return [record["u"] for record in cursor]


def get_all_usernames():
    """
    Returns a list of all usernames currently in the database.
    Used for autocomplete or validation checks.

    Cypher: MATCH (u:User) RETURN u.username as username
    """
    cursor = DB.get().run("MATCH (u:User) RETURN u.username as username")
    return [record["username"] for record in cursor]
