import PyPDF2
import numpy as np
from typing import List, Dict
import os
from sentence_transformers import SentenceTransformer
import chromadb
import os

class DocumentProcessor:
    def __init__(self):
        self.chunk_size = 1000
        self.chunk_overlap = 200
        self.documents = []

    def _get_embeddings(self, texts):
        return self.embedding_model.encode(texts).tolist()

    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        start = 0
        text_len = len(text)
        
        while start < text_len:
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
            
        return chunks

    def process_pdf(self, pdf_path: str) -> int:
        """Process a PDF document and store it in the vector database."""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                full_text = ""
                
                # Extract text from each page
                for page in pdf_reader.pages:
                    full_text += page.extract_text() + "\n"
                
                # Split text into chunks
                chunks = self._chunk_text(full_text)
                
                # Prepare data for ChromaDB
                metadata = [{"source": pdf_path, "chunk_index": i} for i in range(len(chunks))]
                ids = [f"doc_{i}" for i in range(len(chunks))]
                
                # Add to ChromaDB
                self.collection.add(
                    documents=chunks,
                    metadatas=metadata,
                    ids=ids
                )
                
                return len(chunks)
                
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return 0

    def search(self, query, n_results=5):
        """Search for relevant document chunks."""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results
