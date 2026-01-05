from typing import List, Optional

class SimpleTextSplitter:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def create_documents(self, texts: List[str], metadatas: Optional[List[dict]] = None) -> List[any]:
        # Mimics LangChain's Document structure for compatibility
        from langchain_core.documents import Document
        
        documents = []
        for i, text in enumerate(texts):
            metadata = metadatas[i] if metadatas else {}
            chunks = self.split_text(text)
            for chunk in chunks:
                documents.append(Document(page_content=chunk, metadata=metadata.copy()))
        return documents

    def split_documents(self, documents: List[any]) -> List[any]:
        from langchain_core.documents import Document
        
        new_docs = []
        for doc in documents:
            chunks = self.split_text(doc.page_content)
            for chunk in chunks:
                new_docs.append(Document(page_content=chunk, metadata=doc.metadata.copy()))
        return new_docs

    def split_text(self, text: str) -> List[str]:
        if not text:
            return []
        
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = min(start + self.chunk_size, text_len)
            
            # If we're not at the end, try to find the last space to avoid cutting words
            if end < text_len:
                last_space = text.rfind(' ', start, end)
                if last_space != -1 and last_space > start:
                    end = last_space
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - self.chunk_overlap
            if start < 0: # Should not happen with current logic but safe guard
                start = 0
            if start >= end: # Prevent infinite loop if overlap >= size or no progress
                start = end
        
        return chunks
