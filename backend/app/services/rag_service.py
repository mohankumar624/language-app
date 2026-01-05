from app.services.custom_embeddings import SafeOpenAIEmbeddings
from app.services.custom_splitter import SimpleTextSplitter
from app.services.custom_vectorstore import SimpleVectorStore, Document
from app.core.config import settings
import os

class RagService:
    def __init__(self):
        self.embeddings = SafeOpenAIEmbeddings(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        self.vector_store = SimpleVectorStore(persist_directory=settings.CHROMA_DB_PATH) # Reusing path config for simplicity
        self.text_splitter = SimpleTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

    async def ingest_text(self, text: str, metadata: dict = None):
        """Ingests raw text into the vector store."""
        docs = self.text_splitter.create_documents([text], metadatas=[metadata or {}])
        
        # specific to custom vectorstore: need to generate embeddings first
        texts = [d.page_content for d in docs]
        embeddings = self.embeddings.embed_documents(texts)
        
        # convert to custom Document if needed, but SimpleTextSplitter returns semi-compatible objs
        # let's assume they are compatible enough or convert
        custom_docs = [Document(d.page_content, d.metadata) for d in docs]
        
        self.vector_store.add_documents(custom_docs, embeddings)
        return len(docs)
    
    async def ingest_file(self, file_path: str, metadata: dict = None):
        """Ingests a text file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
            
            docs = self.text_splitter.create_documents([text], metadatas=[metadata or {}])
            
            texts = [d.page_content for d in docs]
            embeddings = self.embeddings.embed_documents(texts)
            
            custom_docs = [Document(d.page_content, d.metadata) for d in docs]
            
            self.vector_store.add_documents(custom_docs, embeddings)
            return len(custom_docs)
        except Exception as e:
            print(f"Error ingesting file {file_path}: {e}")
            return 0

    async def get_relevant_context(self, query: str, k: int = 3):
        """Retrieves k most relevant documents."""
        query_embedding = self.embeddings.embed_query(query)
        docs = self.vector_store.similarity_search(query_embedding, k=k)
        return docs

rag_service = RagService()
