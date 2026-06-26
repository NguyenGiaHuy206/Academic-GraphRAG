"""Qdrant vector store client."""
from typing import List, Dict, Any, Optional
import uuid
import numpy as np


class QdrantClient:
    """Qdrant vector store client."""

    def __init__(self, url: str, api_key: Optional[str] = None):
        self.url = url
        self.api_key = api_key or None
        self.client = None
        self._connect()

    def _connect(self):
        """Connect to Qdrant."""
        try:
            from qdrant_client import QdrantClient as RawQdrantClient
        except ImportError as exc:
            raise ImportError(
                "qdrant-client is required for vector store operations. "
                "Install project requirements before indexing vectors."
            ) from exc

        try:
            self.client = RawQdrantClient(
                url=self.url,
                api_key=self.api_key,
                check_compatibility=False,
            )
        except TypeError:
            self.client = RawQdrantClient(url=self.url, api_key=self.api_key)

    def upsert_vectors(
        self,
        collection: str,
        vectors: List[np.ndarray],
        metadata: List[Dict[str, Any]],
        batch_size: int = 128,
    ):
        """Upsert vectors into collection."""
        if len(vectors) != len(metadata):
            raise ValueError("vectors and metadata must have the same length")
        if not vectors:
            return

        from qdrant_client.models import Distance, PointStruct, VectorParams

        vector_array = np.asarray(vectors, dtype=np.float32)
        vector_size = int(vector_array.shape[1])
        self.ensure_collection(collection, vector_size, VectorParams, Distance)

        points = []
        for index, vector in enumerate(vector_array):
            payload = dict(metadata[index])
            source_id = str(payload.get("chunk_id") or payload.get("id") or index)
            point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, source_id))
            payload["source_id"] = source_id
            points.append(
                PointStruct(
                    id=point_id,
                    vector=vector.tolist(),
                    payload=payload
                )
            )

        for start in range(0, len(points), batch_size):
            batch = points[start:start + batch_size]
            self.client.upsert(collection_name=collection, points=batch)

    def search(self, collection: str, query_vector: np.ndarray, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for similar vectors."""
        vector = np.asarray(query_vector, dtype=np.float32).tolist()

        if hasattr(self.client, "search"):
            results = self.client.search(
                collection_name=collection,
                query_vector=vector,
                limit=limit
            )
        else:
            results = self.client.query_points(
                collection_name=collection,
                query=vector,
                limit=limit
            ).points

        return [
            {
                "id": str(result.id),
                "score": result.score,
                **(result.payload or {})
            }
            for result in results
        ]

    def ensure_collection(self, collection: str, vector_size: int, vector_params_cls, distance_cls):
        """Create collection if it does not exist."""
        exists = False
        if hasattr(self.client, "collection_exists"):
            exists = self.client.collection_exists(collection_name=collection)
        else:
            collections = self.client.get_collections().collections
            exists = any(item.name == collection for item in collections)

        if not exists:
            self.client.create_collection(
                collection_name=collection,
                vectors_config=vector_params_cls(
                    size=vector_size,
                    distance=distance_cls.COSINE
                )
            )
