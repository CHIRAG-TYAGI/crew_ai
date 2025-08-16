from fastapi import FastAPI, HTTPException, UploadFile, File, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import shutil
import os

from document_processor import DocumentProcessor
from web_searcher import WebSearcher
from research_agent import ResearchAgent

app = FastAPI(title="Research Assistant API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
web_searcher = WebSearcher()
research_agent = ResearchAgent()

# Mount templates and static files
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize document processor
doc_processor = DocumentProcessor()

class Query(BaseModel):
    text: str

class Response(BaseModel):
    answer: str
    summary: str
    sources: List[str]

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Create data directory if it doesn't exist
        os.makedirs("data", exist_ok=True)
        
        # Save the uploaded file
        file_path = f"data/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process the PDF
        num_chunks = doc_processor.process_pdf(file_path)
        return {"message": f"Successfully processed PDF and created {num_chunks} chunks"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def process_query(query: Query):
    try:
        print(f"\n[INFO] Received query: {query.text}")
        
        # First, check if we have any documents loaded
        print(f"[DEBUG] Current documents in processor: {len(doc_processor.documents)}")
        if not doc_processor.documents:
            return Response(
                answer="Please upload a PDF document first.",
                summary="No document uploaded",
                sources=[]
            )
        
        # Search in local documents
        print("[INFO] Searching local documents...")
        local_results = doc_processor.search(query.text)
        print(f"[DEBUG] Raw search results: {local_results}")
        
        local_texts = []
        if local_results["documents"] and local_results["documents"][0]:
            local_texts = local_results["documents"][0]
        print(f"[INFO] Found {len(local_texts)} relevant document chunks")

        # Perform web search
        print("[INFO] Performing web search...")
        try:
            web_results = web_searcher.search(query.text)
            print(f"[INFO] Found {len(web_results)} web results")
            if not web_results:
                print("[WARNING] Web search returned no results, continuing with local results only")
        except Exception as e:
            print(f"[WARNING] Web search failed: {str(e)}")
            print("[INFO] Continuing with local results only")
            web_results = []

        # Use research agent to analyze and combine results
        try:
            print("[INFO] Analyzing and combining results...")
            final_response = research_agent.analyze_and_combine(
                query=query.text,
                local_results=local_texts,
                web_results=web_results if isinstance(web_results, list) else []
            )
            
            if not isinstance(final_response, dict) or "answer" not in final_response:
                print("[WARNING] Research agent returned unexpected format:", final_response)
                return Response(
                    answer="I apologize, but I encountered an error while processing your request.",
                    summary="Error processing request",
                    sources=[]
                )
                
            return Response(
                answer=final_response["answer"],
                summary=final_response.get("summary", "No summary available"),
                sources=final_response.get("sources", [])
            )
        except Exception as e:
            print(f"[ERROR] Error in research agent analysis: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="An error occurred while analyzing the results"
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
    except Exception as e:
        print(f"Error starting server: {e}")
        import sys
        sys.exit(1)
