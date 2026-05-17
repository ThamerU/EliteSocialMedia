from datetime import datetime
from database.connection import DB

# ──────────────────────────────────────────────────────────────────────────────
# MODEL — Messages
# Handles all chat message operations.
#
# Design decision: messages are stored as RELATIONSHIP PROPERTIES, not as nodes.
# Each message = a :SENT_MESSAGE relationship between two User nodes.
# The relationship itself holds: content (text) and timestamp.
#
# Why relationships instead of nodes?
# Finding all messages between Ali and Sara is one pattern match:
#   MATCH (ali)-[m:SENT_MESSAGE]-(sara)
# In SQL, this would require a separate Messages table with foreign keys.
# ──────────────────────────────────────────────────────────────────────────────


def send_message(sender, receiver, content):
    """
    Creates a new :SENT_MESSAGE relationship from sender to receiver.

    The relationship is DIRECTED (sender → receiver) so we always know
    who wrote the message. The content and timestamp are stored as
    properties on the relationship itself.

    Cypher:
        MATCH (a:User {username:$s}), (b:User {username:$r})
        CREATE (a)-[:SENT_MESSAGE {content:$content, timestamp:$ts}]->(b)
    """
    DB.get().run(
        """
        MATCH (a:User {username:$s}),(b:User {username:$r})
        CREATE (a)-[:SENT_MESSAGE {content:$content, timestamp:$ts}]->(b)
        """,
        s=sender, r=receiver, content=content, ts=str(datetime.now())
    )


def get_conversation(user1, user2):
    """
    Retrieves the full conversation between two users, sorted by time.

    The UNDIRECTED pattern -[m:SENT_MESSAGE]- matches messages in BOTH directions:
      - (user1)-[m]->(user2)  — messages user1 sent
      - (user2)-[m]->(user1)  — messages user2 sent

    startNode(m) returns the node the relationship arrow points FROM —
    this tells us who the sender is, regardless of which direction we matched.

    ORDER BY m.timestamp sorts chronologically (oldest first).

    Returns a list of tuples: (sender_username, message_content, timestamp_string)
    """
    cursor = DB.get().run(
        """
        MATCH (a:User {username:$u1})-[m:SENT_MESSAGE]-(b:User {username:$u2})
        RETURN startNode(m).username AS sender, m.content AS content, m.timestamp AS ts
        ORDER BY m.timestamp
        """,
        u1=user1, u2=user2
    )
    return [(record["sender"], record["content"], record["ts"]) for record in cursor]


def get_sent_count(username):
    """
    Returns the total number of messages this user has sent to anyone.

    The DIRECTED pattern -[m:SENT_MESSAGE]-> counts only outgoing messages.
    .evaluate() returns just the first value of the first result row (the count integer).
    """
    result = DB.get().run(
        "MATCH (u:User {username:$u})-[m:SENT_MESSAGE]->() RETURN COUNT(m) AS count",
        u=username
    ).evaluate()
    return result if result is not None else 0


def get_received_count(username):
    """
    Returns the total number of messages this user has received from anyone.

    The pattern ()-[m:SENT_MESSAGE]->(u) counts only INCOMING messages
    (the arrow points TO this user).
    """
    result = DB.get().run(
        "MATCH ()-[m:SENT_MESSAGE]->(u:User {username:$u}) RETURN COUNT(m) AS count",
        u=username
    ).evaluate()
    return result if result is not None else 0
