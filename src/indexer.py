import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer


class HybridIndex:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        print(f"Loading embedding model {model_name} ...")
        self.model = SentenceTransformer(model_name)
        self.faiss_index = None
        self.bm25 = None
        self.chunks = []

    def build(self, functions: list):
        if not functions:
            raise ValueError("No functions to index")

        self.chunks = functions
        texts = [
            f"{f['file']}::{f['name']}\n{f['code']}" for f in functions
        ]

        # Vector index
        print(f"Embedding {len(texts)} functions ...")
        embeddings = self.model.encode(texts, show_progress_bar=True)
        dim = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatL2(dim)
        self.faiss_index.add(np.array(embeddings, dtype=np.float32))

        # BM25 index
        print("Building BM25 index ...")
        tokenized = [t.lower().split() for t in texts]
        self.bm25 = BM25Okapi(tokenized)

        print(f"Indexed {len(functions)} functions")

    def search(self, query: str, top_k: int = 5):
        q_emb = self.model.encode([query])
        _, vector_idx = self.faiss_index.search(
            np.array(q_emb, dtype=np.float32), top_k * 2
        )
        vector_results = [int(i) for i in vector_idx[0]]

        bm25_scores = self.bm25.get_scores(query.lower().split())
        bm25_idx = np.argsort(bm25_scores)[::-1][:top_k * 2]
        bm25_results = [int(i) for i in bm25_idx]

        merged = []
        seen = set()
        for i in range(max(len(vector_results), len(bm25_results))):
            for src in (vector_results, bm25_results):
                if i < len(src) and src[i] not in seen:
                    seen.add(src[i])
                    merged.append(src[i])
                    if len(merged) >= top_k:
                        return [self.chunks[j] for j in merged]
        return [self.chunks[j] for j in merged]
    

    def search_vector_only(self, query: str, top_k: int = 5):
        """Vector-only retrieval, for baseline comparison."""
        q_emb = self.model.encode([query])
        _, vector_idx = self.faiss_index.search(
            np.array(q_emb, dtype=np.float32), top_k
        )
        return [self.chunks[int(i)] for i in vector_idx[0]]
