import json
import os
import math
from typing import List, Dict, Any

class Document:
    def __init__(self, page_content: str, metadata: dict = None):
        self.page_content = page_content
        self.metadata = metadata or {}

class SimpleVectorStore:
    def __init__(self, persist_directory: str = None):
        self.documents = [] # List[Document]
        self.embeddings = [] # List[List[float]]
        self.persist_directory = persist_directory
        
        if persist_directory and os.path.exists(os.path.join(persist_directory, "db.json")):
            self.load()

    def add_documents(self, docs: List[Document], embeddings: List[List[float]]):
        self.documents.extend(docs)
        self.embeddings.extend(embeddings)
        if self.persist_directory:
            self.save()

    def similarity_search(self, query_embedding: List[float], k: int = 3) -> List[Document]:
        if not self.documents:
            return []

        scores = []
        for i, emp in enumerate(self.embeddings):
            score = self.cosine_similarity(query_embedding, emp)
            scores.append((score, i))
        
        scores.sort(key=lambda x: x[0], reverse=True)
        top_k_indices = [idx for _, idx in scores[:k]]
        
        return [self.documents[i] for i in top_k_indices]

    def cosine_similarity(self, v1: List[float], v2: List[float]) -> float:
        dot_product = sum(a * b for a, b in zip(v1, v2))
        magnitude1 = math.sqrt(sum(a * a for a in v1))
        magnitude2 = math.sqrt(sum(b * b for b in v2))
        if magnitude1 == 0 or magnitude2 == 0:
            return 0
        return dot_product / (magnitude1 * magnitude2)

    def save(self):
        if not self.persist_directory:
            return
        os.makedirs(self.persist_directory, exist_ok=True)
        data = {
            "documents": [{"page_content": d.page_content, "metadata": d.metadata} for d in self.documents],
            "embeddings": self.embeddings
        }
        with open(os.path.join(self.persist_directory, "db.json"), "w") as f:
            json.dump(data, f)

    def load(self):
        try:
            with open(os.path.join(self.persist_directory, "db.json"), "r") as f:
                data = json.load(f)
                self.documents = [Document(d["page_content"], d["metadata"]) for d in data["documents"]]
                self.embeddings = data["embeddings"]
        except Exception as e:
            print(f"Error loading vector store: {e}")
