from datetime import datetime
from database.connection import DB

# ──────────────────────────────────────────────────────────────────────────────
# MODEL — Friends & Relationships
# Handles everything related to friendships:
#   - Sending / accepting / rejecting friend requests
#   - Querying the friends list
#   - Generating friend recommendations (friends-of-friends algorithm)
# ──────────────────────────────────────────────────────────────────────────────

# Whitelist of allowed relationship types — prevents Cypher injection.
# If the user types a malicious string as the rel type, it gets replaced with FRIEND.
ALLOWED_REL_TYPES = {"FRIEND", "BROTHER", "COWORKER"}


def send_friend_request(from_username, to_username):
    """
    Creates a :FRIEND_REQUEST relationship from one user to another.

    Before creating, we check two things:
      1. Is there already a pending request from this user?
      2. Are they already connected (FRIEND / BROTHER / COWORKER)?

    If either check fails, we return an error message instead of creating a duplicate.

    The relationship is DIRECTED: (from_user)-[:FRIEND_REQUEST]->(to_user)
    This lets us know who sent the request and who needs to respond.
    """
    graph = DB.get()

    # Check 1: Is there already a pending FRIEND_REQUEST from→to?
    # .data() returns a list of result dicts; empty list means no match found.
    existing = graph.run(
        "MATCH (a:User {username:$f})-[r:FRIEND_REQUEST]->(b:User {username:$t}) RETURN r",
        f=from_username, t=to_username
    ).data()
    if existing:
        return False, "Request already sent"

    # Check 2: Are they already connected by any relationship?
    # The undirected pattern -[r]- matches regardless of arrow direction.
    already_connected = graph.run(
        """
        MATCH (a:User {username:$f})-[r]-(b:User {username:$t})
        WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
        RETURN r LIMIT 1
        """,
        f=from_username, t=to_username
    ).data()
    if already_connected:
        return False, "Already connected"

    # Both checks passed — create the pending request relationship
    # Cypher: MATCH both users, then CREATE the relationship between them
    graph.run(
        """
        MATCH (a:User {username:$f}),(b:User {username:$t})
        CREATE (a)-[:FRIEND_REQUEST {timestamp:$ts}]->(b)
        """,
        f=from_username, t=to_username, ts=str(datetime.now())
    )
    return True, "Request sent"


def get_pending_requests(username):
    """
    Returns a list of User nodes who have sent a friend request TO this user.

    Cypher pattern: (sender)-[:FRIEND_REQUEST]->(current_user)
    We only return the sender node — the view will display their username.
    """
    cursor = DB.get().run(
        "MATCH (sender:User)-[:FRIEND_REQUEST]->(u:User {username:$u}) RETURN sender",
        u=username
    )
    return [record["sender"] for record in cursor]


def accept_friend_request(from_username, to_username, rel_type):
    """
    Accepts a friend request by:
      1. Deleting the temporary :FRIEND_REQUEST relationship
      2. Creating the permanent relationship with the chosen type

    rel_type must be one of: FRIEND, BROTHER, COWORKER (validated against whitelist).
    The new relationship gets a 'since' timestamp so we know when they connected.

    Why f-string for relationship type?
    Cypher relationship types cannot be parameterized (unlike property values),
    so we use an f-string BUT only after validating against the whitelist above —
    this makes it safe.
    """
    rel_type = rel_type.upper().strip()
    if rel_type not in ALLOWED_REL_TYPES:
        rel_type = "FRIEND"  # fall back to FRIEND if invalid type given

    graph = DB.get()

    # Step 1: Delete the pending FRIEND_REQUEST
    graph.run(
        "MATCH (a:User {username:$f})-[r:FRIEND_REQUEST]->(b:User {username:$t}) DELETE r",
        f=from_username, t=to_username
    )

    # Step 2: Create the actual relationship (e.g., :FRIEND, :BROTHER, :COWORKER)
    # The relationship type is injected as an f-string — safe because rel_type
    # is validated against ALLOWED_REL_TYPES before reaching this line.
    graph.run(
        f"""
        MATCH (a:User {{username:$f}}),(b:User {{username:$t}})
        CREATE (a)-[:{rel_type} {{since:$since}}]->(b)
        """,
        f=from_username, t=to_username, since=str(datetime.now())
    )


def reject_friend_request(from_username, to_username):
    """
    Rejects a friend request by simply deleting the :FRIEND_REQUEST relationship.
    No new relationship is created — the users remain unconnected.
    """
    DB.get().run(
        "MATCH (a:User {username:$f})-[r:FRIEND_REQUEST]->(b:User {username:$t}) DELETE r",
        f=from_username, t=to_username
    )


def get_friends(username):
    """
    Returns all users connected to this user by any friendship relationship.

    The UNDIRECTED pattern -[r]- finds the relationship regardless of which
    direction the arrow was created. This is important because:
      - Ali accepted Sara → (ali)-[:FRIEND]->(sara)
      - But Sara's friends list should also show Ali
      - The undirected pattern -[r]- matches both (ali)→(sara) and (sara)→(ali)

    Returns a list of tuples: (friend_node, relationship_type_string)
    """
    cursor = DB.get().run(
        """
        MATCH (u:User {username:$u})-[r]-(friend:User)
        WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
        RETURN DISTINCT friend, type(r) AS rel_type
        """,
        u=username
    )
    return [(record["friend"], record["rel_type"]) for record in cursor]


def get_friend_count(username):
    """
    Returns the total number of distinct friends this user has.

    COUNT(DISTINCT friend) avoids double-counting if there are multiple paths.
    .evaluate() returns the first value from the first record — here it's the count integer.
    """
    result = DB.get().run(
        """
        MATCH (u:User {username:$u})-[r]-(friend:User)
        WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
        RETURN COUNT(DISTINCT friend) AS count
        """,
        u=username
    ).evaluate()
    return result if result is not None else 0


def get_relationship_stats(username):
    """
    Returns a breakdown of how many friends of each relationship type the user has.
    Used in the Statistics screen to draw the bar chart.

    Example return: {"FRIEND": 3, "COWORKER": 1}

    Cypher: GROUP BY relationship type with COUNT — similar to SQL GROUP BY.
    """
    cursor = DB.get().run(
        """
        MATCH (u:User {username:$u})-[r]-(friend:User)
        WHERE type(r) IN ['FRIEND','BROTHER','COWORKER']
        RETURN type(r) AS rel_type, COUNT(DISTINCT friend) AS count
        """,
        u=username
    )
    return {record["rel_type"]: record["count"] for record in cursor}


def recommend_friends(username):
    """
    Feature 6 — Friends-of-Friends recommendation algorithm.

    Logic:
      1. Find all of THIS user's friends (1 hop)
      2. Find all THEIR friends (2 hops) — these are potential suggestions
      3. Exclude people already connected to THIS user
      4. Exclude THIS user themselves
      5. Count how many mutual friends each suggestion shares
      6. Return top 5 sorted by most mutuals

    This is where Neo4j shines over SQL — a 2-hop graph traversal is written
    as a single natural pattern match, no complex JOINs needed.

    Cypher pattern:
        (u)-[r1]-(mutual)-[r2]-(suggested)
        This reads: "u is connected to mutual, who is also connected to suggested"

    Returns list of tuples: (suggested_user_node, mutual_friend_count)
    """
    cursor = DB.get().run(
        """
        MATCH (u:User {username:$u})-[r1]-(mutual:User)-[r2]-(suggested:User)
        WHERE type(r1) IN ['FRIEND','BROTHER','COWORKER']
          AND type(r2) IN ['FRIEND','BROTHER','COWORKER']
          AND NOT (u)-[]-(suggested)
          AND suggested.username <> $u
        RETURN DISTINCT suggested, COUNT(mutual) AS mutual_count
        ORDER BY mutual_count DESC
        LIMIT 5
        """,
        u=username
    )
    return [(record["suggested"], record["mutual_count"]) for record in cursor]
