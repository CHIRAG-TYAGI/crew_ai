```mermaid
graph TD
    subgraph Frontend
        A[Web Interface] --> B[File Upload Component]
        A --> C[Query Component]
        A --> D[Response Display]
    end

    subgraph Backend
        E[FastAPI Server] --> F[Document Processor]
        F --> G[Text Chunker]
        F --> H[Search Engine]
        E --> I[Template Engine]
    end

    subgraph Storage
        J[In-Memory Store] --> K[Document Chunks]
        J --> L[Metadata]
    end

    B -- Upload PDF --> E
    C -- Submit Query --> E
    F -- Store Chunks --> J
    H -- Retrieve Data --> J
    E -- Return Results --> D

    style Frontend fill:#f9f,stroke:#333,stroke-width:2px
    style Backend fill:#bbf,stroke:#333,stroke-width:2px
    style Storage fill:#bfb,stroke:#333,stroke-width:2px
```

```mermaid
sequenceDiagram
    participant U as User
    participant W as Web Interface
    participant S as Server
    participant P as PDF Processor
    participant D as Document Store

    %% PDF Upload Flow
    U->>W: Upload PDF
    W->>S: POST /upload
    S->>P: Process PDF
    P->>P: Extract Text
    P->>P: Create Chunks
    P->>D: Store Chunks
    D-->>S: Confirm Storage
    S-->>W: Return Status
    W-->>U: Show Confirmation

    %% Query Flow
    U->>W: Submit Question
    W->>S: POST /query
    S->>D: Search Chunks
    D-->>S: Return Matches
    S->>S: Format Response
    S-->>W: Return Answer
    W-->>U: Display Results
```

```mermaid
classDiagram
    class FastAPIServer {
        +handle_upload()
        +process_query()
        +serve_interface()
    }

    class DocumentProcessor {
        -chunk_size: int
        -chunk_overlap: int
        -documents: list
        +process_pdf()
        +search()
        -_chunk_text()
        -_get_embeddings()
    }

    class WebInterface {
        +upload_form
        +query_form
        +response_display
        +handle_upload()
        +handle_query()
    }

    class Document {
        +text: string
        +metadata: dict
    }

    FastAPIServer --> DocumentProcessor
    DocumentProcessor --> Document
    WebInterface --> FastAPIServer
```
