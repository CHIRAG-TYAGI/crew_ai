# Research Assistant

A research assistant application that combines document analysis with web search capabilities.

## Architecture / Agent Flow
```text
User Query / PDF
      |
      v
Document Processor + Tavily Web Searcher
      |
      v
FastAPI Research Response
```

## Local Development

### Environment Setup
1. Create a virtual environment:
```bash
python -m venv .venv
```

2. Activate the virtual environment:
- Windows:
```bash
.\.venv\Scripts\activate
```
- Linux/Mac:
```bash
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root with your API keys:
```
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

### Running Locally
Navigate to the simple_app directory and run:
```bash
cd simple_app
uvicorn main:app --reload
```

The application will be available at: http://127.0.0.1:8000

## Deployment on Render

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Configure the following:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd simple_app && uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Environment Variables:
     - GROQ_API_KEY
     - TAVILY_API_KEY
     - PYTHON_VERSION: 3.11.0

### File Structure
```
rtb/
├── simple_app/
│   ├── main.py              # FastAPI application
│   ├── document_processor.py # Document processing
│   ├── web_searcher.py      # Web search integration
│   ├── research_agent.py    # Research agent
│   └── templates/
│       └── index.html       # Web interface
├── requirements.txt         # Project dependencies
└── .env                    # Environment variables (local only)
```

### API Endpoints
- `GET /`: Web interface
- `POST /upload`: Upload PDF documents
- `POST /query`: Process queries and get responses

### Important Notes
- Ensure all environment variables are properly set
- For production, configure proper CORS settings
- Keep your API keys secure
- Monitor API usage limits
