from typing import List
from langchain_core.embeddings import Embeddings
from openai import OpenAI
import os

class SafeOpenAIEmbeddings(Embeddings):
    def __init__(self, api_key: str, base_url: str = None, model: str = "text-embedding-3-small"):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        texts = [t.replace("\n", " ") for t in texts]
        if not texts:
            return []
        data = self.client.embeddings.create(input=texts, model=self.model).data
        return [d.embedding for d in data]

    def embed_query(self, text: str) -> List[float]:
        text = text.replace("\n", " ")
        data = self.client.embeddings.create(input=[text], model=self.model).data
        return data[0].embedding
