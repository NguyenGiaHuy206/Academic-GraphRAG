"""Neo4j client wrapper."""
from typing import List, Dict, Any, Optional


class Neo4jClient:
    """Neo4j database client."""

    def __init__(self, uri: str, user: str, password: str):
        self.uri = uri
        self.user = user
        self.password = password
        self.driver = None
        self._connect()

    def _connect(self):
        """Connect to Neo4j database."""
        try:
            from neo4j import GraphDatabase
        except ImportError as exc:
            raise ImportError(
                "neo4j is required for graph database operations. "
                "Install project requirements before using Neo4j."
            ) from exc

        self.driver = GraphDatabase.driver(
            self.uri,
            auth=(self.user, self.password)
        )

    def execute_query(self, query: str, parameters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Execute a Cypher query."""
        if self.driver is None:
            self._connect()

        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]

    def close(self):
        """Close database connection."""
        if self.driver is not None:
            self.driver.close()
            self.driver = None
