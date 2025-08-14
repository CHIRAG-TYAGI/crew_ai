from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import os

from document_processor import DocumentProcessor
from web_searcher import WebSearcher
from query_router import QueryRouter
from response_generator import ResponseGenerator

app = FastAPI(title="Research Assistant API")

# Initialize components
document_processor = DocumentProcessor()
web_searcher = WebSearcher()
query_router = QueryRouter()
response_generator = ResponseGenerator()

class Query(BaseModel):
    text: str
    use_web_search: Optional[bool] = True

class Response(BaseModel):
    answer: str
    sources: List[str]

@app.post("/query", response_model=Response)
async def process_query(query: Query):
    try:
        # Route the query
        routing_result = query_router.route_query(
            query.text,
            local_docs_available=True
        )

        context = []
        sources = []

        # Get local document results if needed
        if routing_result.get("use_local_docs", True):
            local_results = document_processor.search(query.text)
            if local_results:
                context.extend(local_results["documents"][0])
                sources.extend([f"Local Document: {meta.get('source', 'Unknown')}" 
                              for meta in local_results["metadatas"][0]])

        # Get web search results if needed
        if routing_result.get("use_web_search", True) and query.use_web_search:
            web_results = web_searcher.search(query.text)
            if web_results:
                context.extend([result["content"] for result in web_results])
                sources.extend([result["url"] for result in web_results])

        # Generate response
        answer = response_generator.generate_response(query.text, context)

        return Response(answer=answer, sources=sources)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload_pdf")
async def upload_pdf(file_path: str):
    try:
        num_chunks = document_processor.process_pdf(file_path)
        return {"message": f"Successfully processed PDF and created {num_chunks} chunks"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
