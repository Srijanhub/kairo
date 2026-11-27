import os
from typing import List, Dict, Any, Optional
import pydantic
try:
    from pydantic.v1 import BaseSettings
    pydantic.BaseSettings = BaseSettings
except Exception:
    pass
import chromadb
from backend.app.config import settings

# Patch ChromaDB Collection for Pydantic v2 compatibility
try:
    from chromadb.api.models.Collection import Collection
    _orig_collection_init = Collection.__init__
    def _pydantic_v2_collection_init(self, client, name, id, embedding_function=None, metadata=None):
        super(Collection, self).__init__(name=name, metadata=metadata, id=id)
        self._client = client
        if embedding_function is not None:
            self._embedding_function = embedding_function
        else:
            import chromadb.utils.embedding_functions as ef
            self._embedding_function = ef.SentenceTransformerEmbeddingFunction()
    Collection.__init__ = _pydantic_v2_collection_init
except Exception:
    pass

class VectorStoreManager:
    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        os.makedirs(self.persist_dir, exist_ok=True)
        if hasattr(chromadb, "PersistentClient"):
            self.client = chromadb.PersistentClient(path=self.persist_dir)
        else:
            self.client = chromadb.Client(chromadb.config.Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=self.persist_dir
            ))
        
        # Initialize standard collections
        self.past_threads = self.client.get_or_create_collection(
            name="past_threads",
            metadata={"description": "Historical email threads for conversational context"}
        )
        self.tone_samples = self.client.get_or_create_collection(
            name="tone_samples",
            metadata={"description": "User sent emails for tone and style modeling"}
        )
        self.knowledge_docs = self.client.get_or_create_collection(
            name="knowledge_docs",
            metadata={"description": "Organizational knowledge, policies, and board guidelines"}
        )

    def search_knowledge(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        results = self.knowledge_docs.query(query_texts=[query], n_results=n_results)
        return self._format_results(results)

    def search_past_threads(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        results = self.past_threads.query(query_texts=[query], n_results=n_results)
        return self._format_results(results)

    def get_tone_samples(self, query: str = "executive email reply", n_results: int = 3) -> List[Dict[str, Any]]:
        results = self.tone_samples.query(query_texts=[query], n_results=n_results)
        return self._format_results(results)

    def _format_results(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        formatted = []
        if not results or not results.get("documents") or not results["documents"][0]:
            return formatted

        docs = results["documents"][0]
        metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
        distances = results["distances"][0] if results.get("distances") else [1.0] * len(docs)
        ids = results["ids"][0] if results.get("ids") else [""] * len(docs)

        for doc_id, doc, meta, dist in zip(ids, docs, metas, distances):
            # Chroma returns L2 distance or cosine distance depending on space
            # Cosine similarity roughly = 1 - distance (for cosine metric)
            similarity = max(0.0, 1.0 - (dist / 2.0))
            formatted.append({
                "id": doc_id,
                "content": doc,
                "metadata": meta,
                "distance": dist,
                "similarity": similarity
            })
        return formatted

# Singleton instance
vector_store = VectorStoreManager()
