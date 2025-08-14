# Research Assistant Application Documentation

## Overview
The Research Assistant is an intelligent system designed to help users understand technical papers through an interactive web interface. The application processes PDF documents, enables semantic search, and provides relevant answers to user queries based on the document content.

## System Architecture

```
+-------------------+     +-----------------+     +------------------+
|   Web Interface   |     |  FastAPI Server |     | Document Store  |
| (HTML/JavaScript) | --> | (Python/FastAPI)| --> | (In-Memory/     |
|                   |     |                 |     |  Python Objects) |
+-------------------+     +-----------------+     +------------------+
        ^                        |                        |
        |                        v                        v
+-------------------+     +-----------------+     +------------------+
|    User Input     |     | PDF Processing  |     |  Text Chunking  |
| (PDF/Questions)   |     | (PyPDF2)        |     |   & Search     |
+-------------------+     +-----------------+     +------------------+

```

## Core Components

### 1. Frontend Layer
- **Technology**: HTML, JavaScript
- **Features**:
  - PDF file upload interface
  - Question input form
  - Response display area
  - Real-time interaction with backend API

### 2. Backend Server
- **Technology**: FastAPI (Python)
- **Components**:
  - REST API endpoints
  - File handling
  - Template rendering
  - Error handling
  - Response formatting

### 3. Document Processing Engine
- **Technology**: PyPDF2, Custom Python Classes
- **Features**:
  - PDF text extraction
  - Text chunking
  - Basic keyword-based search
  - Document storage management

## API Endpoints

1. **GET /** 
   - Serves the main web interface
   - Returns: HTML page

2. **POST /upload**
   - Handles PDF file uploads
   - Input: PDF file (multipart/form-data)
   - Output: Processing status and chunk count

3. **POST /query**
   - Processes user questions
   - Input: JSON with query text
   - Output: Relevant answer and source information

## Data Flow

1. **Document Upload Flow**:
   ```
   User -> Upload PDF -> Save to Disk -> Process PDF -> 
   Extract Text -> Create Chunks -> Store in Memory -> Return Status
   ```

2. **Query Flow**:
   ```
   User -> Submit Question -> Search Chunks -> 
   Score Results -> Format Response -> Return Answer
   ```

## Implementation Details

### Document Processing
- Chunk size: 1000 characters
- Overlap: 200 characters
- Storage: In-memory Python objects
- Search: Keyword-based scoring system

### Search Algorithm
1. Convert query to lowercase
2. Split into words
3. Compare with document chunks
4. Score based on word intersection
5. Return top-scoring chunks

## Directory Structure
```
rtb/
├── simple_app/
│   ├── main.py              # FastAPI application
│   ├── document_processor.py # Document processing logic
│   ├── templates/
│   │   └── index.html       # Web interface
│   └── static/              # Static assets
├── data/                    # Uploaded PDFs
└── docs/                    # Documentation
```

## Setup and Dependencies

### Required Python Packages:
- fastapi
- uvicorn
- python-multipart
- jinja2
- PyPDF2
- numpy

### Environment Setup:
1. Create virtual environment
2. Install dependencies
3. Run FastAPI server
4. Access web interface

## Current Limitations
1. In-memory storage (not persistent)
2. Basic keyword search (no semantic search)
3. Single file processing
4. No user session management
5. Limited error handling

## Future Enhancements
1. Implement vector embeddings for semantic search
2. Add persistent storage (database)
3. Multiple file support
4. User authentication
5. Advanced error handling
6. Progress indicators
7. Caching mechanism

## Usage Instructions

1. **Starting the Application**:
   ```bash
   cd simple_app
   python main.py
   ```

2. **Accessing the Interface**:
   - Open browser: http://localhost:8000
   - Upload PDF
   - Ask questions
   - View responses

3. **Best Practices**:
   - Use clear, specific questions
   - Upload readable PDFs
   - Wait for processing completion
   - Review source information
