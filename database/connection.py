from py2neo import Graph


class DB:
    """
    Singleton class that holds a single Neo4j database connection.

    Why singleton? Creating a database connection is expensive (takes time and
    resources). We create it once on the first call to DB.get(), then every
    subsequent call returns the same already-open connection.
    """

    _instance = None  # class-level variable — shared across all instances

    @classmethod
    def get(cls):
        """
        Returns the Neo4j Graph connection, creating it if it doesn't exist yet.

        bolt://localhost:7687  — Bolt is Neo4j's binary protocol. Port 7687 is default.
        auth=("neo4j","12345678") — username and password set in Neo4j Desktop.
        """
        if cls._instance is None:
            cls._instance = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
        return cls._instance

    @classmethod
    def reset(cls):
        """Clears the stored connection (used when reconnecting after an error)."""
        cls._instance = None
