# IntelliDocs: AI-Powered RAG Document Assistant
![CI](https://github.com/your-username/your-repo/actions/workflows/ci-cd.yml/badge.svg)

IntelliDocs is a Retrieval-Augmented Generation (RAG) document assistant designed to deliver grounded answers from uploaded PDF and Word documents. It pairs a **FastAPI** backend with **Google Gemini hosted embeddings and generation**, **ChromaDB**, **BM25 Hybrid Search**, and a **LangGraph StateGraph Agent Workflow**, alongside a **React + TypeScript + Tailwind CSS** dashboard.

---

## 🌟 Key Features

- **Multi-Format Ingestion**: Page-by-page text extraction for PDFs (`pypdf`) and section/heading-aware paragraph extraction for Word documents (`python-docx`).
- **Semantic & Hybrid Search**:
  - **Dense Retrieval**: Google's hosted `gemini-embedding-2-preview` generating 768-dimensional embeddings stored in **ChromaDB**.
  - **Sparse Retrieval**: BM25 keyword matching (`rank_bm25`).
  - **Reciprocal Rank Fusion (RRF)**: Combines dense and sparse ranking ($k=60$).
- **Low-memory hosting**: Embeddings run through Google's API instead of loading PyTorch models in the web service. Local cross-encoder re-ranking is disabled by default and requires the optional `sentence-transformers` package to be installed.
- **Strict Anti-Hallucination Grounding**: Responses are conditioned strictly on retrieved chunks using Google Gemini (`gemini-3.5-flash-lite`), with in-text bracketed citations (`[1]`, `[2]`).
- **Verifiable Citation System**:
  - Automatically verifies in-text citations against retrieved chunk IDs.
  - Strips hallucinated or out-of-context citations.
  - Interactive citation badges in the UI link to the **Citation Inspector Drawer** displaying the exact extracted passage, similarity score, and page/section references.
- **Multi-Turn Conversational Memory**:
  - Maintains conversation history across sessions.
  - Dynamically rewrites follow-up questions to resolve pronouns and coreferences before retrieval.
- **LangGraph Agent Workflow**:
  - Orchestrates: *Question Classifier* $\rightarrow$ *Query Rewriter* $\rightarrow$ *Document Retriever* $\rightarrow$ *Retrieval Evaluator* $\rightarrow$ *Context Builder* $\rightarrow$ *Answer Generator* $\rightarrow$ *Citation Validator*.
  - Self-correcting loop with up to 2 retries if retrieval relevance is insufficient.
- **Server-Sent Events (SSE) Streaming**: Token-by-token real-time streaming answer generation.
- **Experimental Evaluation**: Built-in benchmarking comparing 500, 1000, and 1500 character chunk sizes on latency, chunk count, and similarity.

---

## 🏛️ System Architecture

### Document Ingestion Pipeline

```
User Upload (PDF / DOCX)
    ↓
File & Magic Bytes Validation (Security check)
    ↓
Document Loader (PyPDF page extraction / docx headings)
    ↓
Recursive Character Text Splitter (Configurable chunk_size & overlap)
    ↓
Google Gemini Embedding API (768-dim)
    ↓
ChromaDB Vector Database (Persistent storage, collection partitioned)
```

### Retrieval & Generation Pipeline

```
User Query / Follow-up
    ↓
Conversation Memory & Query Rewriter (Resolves pronouns & coreferences)
    ↓
Hybrid Retrieval (ChromaDB Dense + BM25 Sparse Search)
    ↓
Reciprocal Rank Fusion (RRF Score = w_dense / (60 + rank_dense) + w_bm25 / (60 + rank_bm25))
    ↓
Optional Cross-Encoder Re-ranking (disabled by default)
    ↓
Relevance Thresholding & Context Builder
    ↓
Google Gemini API (Grounded System Prompt with Anti-Hallucination Constraints)
    ↓
Citation Validator (Purges hallucinated citations)
    ↓
Streaming SSE Output & Interactive Citation Drawer
```

---

## 🔬 Experimental Evaluation: Chunk Size Analysis (Historical Baseline)

The results below were collected with the previous local MiniLM embedding model. They are retained as a historical chunking baseline and do not represent measured performance for the current Gemini embedding model.

IntelliDocs includes an automated evaluation benchmark (`backend/scripts/evaluate_chunking.py`) comparing three chunking strategies:

| Strategy | Chunk Size | Chunk Overlap | Chunks Generated | Indexing Time | Avg Retrieval Latency | Avg Top Cosine Similarity |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **500-char** | 500 chars | 100 chars | 13 chunks | 1953.1 ms | 40.03 ms | **0.5373** |
| **1000-char (Default)** | 1000 chars | 200 chars | 4 chunks | **106.7 ms** | **11.27 ms** | 0.4298 |
| **1500-char** | 1500 chars | 300 chars | 2 chunks | 76.7 ms | 11.17 ms | 0.3689 |

### Key Findings:
- **1000-character chunks with 200 overlap (IntelliDocs default)** provide the optimal balance: $4\times$ faster retrieval latency than 500-char chunks while preserving sufficient contextual depth for Google Gemini synthesis.
- **500-character chunks** yield higher fine-grained similarity for single-fact lookups, but increase vector storage overhead and can fragment multi-sentence explanations.
- **1500-character chunks** risk diluting vector semantic density over broad themes, lowering top cosine similarity.

---

## 📐 Embedding Model Dimensionality

- **Model**: `gemini-embedding-2-preview`
- **Output Dimension**: **768**
- **Distance Metric**: Cosine similarity in ChromaDB
- **Hosting**: Embeddings are generated through Google's API to reduce backend memory use.
- **Migration**: Changing embedding models or dimensions makes existing vectors incompatible. Re-upload documents or clear the old ChromaDB collections before using this version.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+ and npm
- Google Gemini API Key

---

### Backend Setup

1. **Navigate to the backend directory and activate the virtual environment**:
   ```bash
   cd backend
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and insert your Gemini API Key:
   ```ini
   GEMINI_API_KEY=your_gemini_api_key_here
   GEMINI_MODEL=gemini-3.5-flash-lite
   EMBEDDING_MODEL_NAME=gemini-embedding-2-preview
   EMBEDDING_DIMENSION=768
   ENABLE_RERANKING=false
   ```

4. **Run Backend Server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   - API Docs: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/api/health`

---

### Frontend Setup

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   npm install
   ```

2. **Launch Development Server**:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173` in your browser.

3. **Build for Production**:
   ```bash
   npm run build
   ```

---

### 🐳 Docker & Docker Compose

Launch the full stack with persistent ChromaDB and file storage:

```bash
docker compose up --build
```
- Frontend UI: `http://localhost:3000`
- Backend API: `http://localhost:8000`

The GitHub Actions pipeline can publish both images to Docker Hub when the
repository has `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` Actions secrets
configured. It publishes the backend as `dasundilshan/rag-document-assistant:backend-latest`
and the frontend as `dasundilshan/rag-document-assistant:frontend-latest`, along
with commit-specific tags. Without those secrets, image publishing is skipped
while the CI tests and Docker builds still run.

---

## 🧪 Testing & Evaluation

### Run Pytest Suite:
```bash
pytest backend/tests/ -v
```

### Run Chunking Evaluation Experiment:
```bash
python backend/scripts/evaluate_chunking.py
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/documents/upload` | Upload and process PDF / DOCX file with chunking and embeddings |
| `GET` | `/api/documents` | List uploaded documents (filterable by `collection_id`) |
| `DELETE` | `/api/documents/{id}` | Delete document file and associated ChromaDB vectors |
| `POST` | `/api/collections` | Create a document collection |
| `GET` | `/api/collections` | List collections with document & chunk counts |
| `DELETE` | `/api/collections/{id}` | Delete a collection and all its documents |
| `POST` | `/api/chat` | Send question and receive grounded JSON answer with citations |
| `POST` | `/api/chat/stream` | Stream generated answer via Server-Sent Events (SSE) |
| `GET` | `/api/conversations` | List conversation sessions |
| `GET` | `/api/conversations/{id}` | Retrieve full conversation message history |
| `DELETE` | `/api/conversations/{id}` | Delete conversation thread |
| `GET` | `/api/health` | Application status, ChromaDB status, model configuration |
| `GET` | `/api/stats` | Real-time documents, chunks, collections, and storage metrics |

---

## 🛡️ License

MIT License. Designed and engineered for production-ready document retrieval and assistant workflows.