import PyPDF2
import numpy as np
from typing import List, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

class DocumentProcessor:
    def __init__(self):
        self.documents = []
        self.chunk_size = 1000
        self.chunk_overlap = 200

    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        words = text.split()
        chunk_size_words = self.chunk_size // 5
        
        for i in range(0, len(words), chunk_size_words - self.chunk_overlap // 5):
            chunk = " ".join(words[i:i + chunk_size_words])
            if chunk:
                chunks.append(chunk)
            
        return chunks

    def process_pdf(self, pdf_path: str) -> int:
        """Process a PDF document and store its chunks."""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                full_text = ""
                
                for page in pdf_reader.pages:
                    full_text += page.extract_text() + "\n"
                
                chunks = self._chunk_text(full_text)
                self.documents.extend([
                    {
                        "text": chunk,
                        "metadata": {"source": pdf_path, "chunk_index": i}
                    } for i, chunk in enumerate(chunks)
                ])
                
                return len(chunks)
                
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return 0

    def search(self, query: str, n_results: int = 5) -> Dict:
        """Search for relevant document chunks using simple keyword matching."""
        try:
            print(f"[DEBUG] Starting search with query: {query}")
            print(f"[DEBUG] Number of documents in memory: {len(self.documents)}")
            
            query_words = set(query.lower().split())
            scored_chunks = []
            
            print(f"[DEBUG] Query words: {query_words}")
            
            for doc in self.documents:
                chunk_words = set(doc["text"].lower().split())
                score = len(query_words.intersection(chunk_words))
                scored_chunks.append((score, doc))
            
            scored_chunks.sort(key=lambda x: x[0], reverse=True)
            top_results = scored_chunks[:n_results]
            
            return {
                "documents": [[doc["text"] for _, doc in top_results]],
                "metadatas": [[doc["metadata"] for _, doc in top_results]],
                "distances": [[score for score, _ in top_results]]
            }
            
        except Exception as e:
            print(f"Error searching documents: {e}")
            return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
