import PyPDF2
import numpy as np
from typing import List, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import chromadb
from chromadb.config import Settings
import os
from sentence_transformers import SentenceTransformer
import hashlib

class DocumentProcessor:
    def __init__(self):
        self.documents = []
        self.chunk_size = 1000
        self.chunk_overlap = 200
        
        # Initialize ChromaDB with new client configuration
        self.client = chromadb.PersistentClient(path="./data/chroma_db")
        
        # Create or get collection
        try:
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"description": "Research documents collection"}
            )
            print("[INFO] Connected to ChromaDB collection")
        except Exception as e:
            print(f"[ERROR] Failed to connect to ChromaDB: {str(e)}")
            raise
            
        # Initialize the embedding model
        try:
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("[INFO] Initialized embedding model")
        except Exception as e:
            print(f"[ERROR] Failed to initialize embedding model: {str(e)}")
            raise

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
        """Process a PDF document and store its chunks in ChromaDB."""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                full_text = ""
                
                for page in pdf_reader.pages:
                    full_text += page.extract_text() + "\n"
                
                chunks = self._chunk_text(full_text)
                
                # Store in both local list and ChromaDB
                new_documents = [
                    {
                        "text": chunk,
                        "metadata": {"source": pdf_path, "chunk_index": i}
                    } for i, chunk in enumerate(chunks)
                ]
                self.documents.extend(new_documents)
                
                # Add to ChromaDB
                texts = [doc["text"] for doc in new_documents]
                ids = [hashlib.md5(text.encode()).hexdigest() for text in texts]
                metadatas = [doc["metadata"] for doc in new_documents]
                
                self.collection.add(
                    documents=texts,
                    ids=ids,
                    metadatas=metadatas
                )
                
                print(f"[INFO] Added {len(chunks)} chunks to ChromaDB")
                return len(chunks)
                
        except Exception as e:
            print(f"Error processing PDF: {e}")
            return 0

    def search(self, query: str, n_results: int = 5) -> Dict:
        """Search for relevant document chunks using ChromaDB's semantic search."""
        try:
            print(f"[DEBUG] Starting semantic search with query: {query}")
            
            # First try ChromaDB's semantic search
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if results["documents"][0]:  # If ChromaDB returns results
                print(f"[DEBUG] Found {len(results['documents'][0])} results using ChromaDB")
                return results
            
            # Fallback to keyword search if ChromaDB returns no results
            print(f"[DEBUG] No ChromaDB results, falling back to keyword search")
            print(f"[DEBUG] Number of documents in memory: {len(self.documents)}")
            
            query_words = set(query.lower().split())
            scored_chunks = []
            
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
