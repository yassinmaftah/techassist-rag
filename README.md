# TechAssist RAG

An intelligent IT support assistant powered by Retrieval-Augmented Generation (RAG), designed to help technicians resolve technical incidents using *The IT Support Handbook* by Mike Halsey.

## Features

- PDF extraction and text cleaning.
- Semantic and hierarchical chunking.
- Local multilingual embeddings.
- Semantic retrieval using ChromaDB.
- Answer generation using LangChain and Groq.
- Source references with document names and page numbers.
- JWT authentication and password hashing.
- Persistent, isolated user history.
- Automated unit and integration tests.
- Deployment with Docker Compose.

## Architecture

```text
PDF Handbook
    |
Text Extraction and Cleaning
    |
Sentence Embeddings
    |
Semantic Parent Chunks
    |
Hierarchical Child Chunks
    |
ChromaDB + Parent Document Store
    |
LangChain Retriever
    |
Prompt + Context + User Question
    |
Groq LLM
    |
Answer + Sources
```

The backend follows a layered architecture:

```text
Router → Service → Repository → PostgreSQL
             |
         RAG Pipeline
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Development language |
| FastAPI | REST API |
| Pydantic | Data validation |
| Pydantic Settings | Centralized configuration |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| PostgreSQL | Users and query history |
| ChromaDB | Vector database |
| LangChain | RAG orchestration |
| FastEmbed | Local embedding generation |
| Groq | LLM inference |
| PyJWT | JWT authentication |
| Argon2 | Password hashing |
| Pytest | Automated testing |
| Docker Compose | Containerized deployment |

## Technical Choices

### Chunking Strategy

The project combines semantic chunking with hierarchical chunking.

Semantic chunking detects topic changes by comparing neighboring sentence embeddings using cosine similarity. Related sentences are grouped into parent chunks, which may span multiple PDF pages.

Parent chunks are then divided into smaller child chunks. The child embeddings are indexed in ChromaDB, while complete parent chunks are persisted separately in JSON.

During retrieval, relevant children are identified and their parent documents are recovered to provide more complete technical context.

Initial configuration:

| Parameter | Value |
|---|---:|
| Child chunk size | 1,000 characters |
| Maximum child overlap | 200 characters |
| Minimum semantic parent size before topic splitting | 1,000 characters |
| Target maximum parent size | 3,500 characters |
| Semantic similarity threshold | 0.40 |
| Retrieval Top-K | 4 |

These parameters are starting values and can be adjusted based on retrieval evaluation.

### Embedding Model

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

This model generates 384-dimensional embeddings locally. It was selected for its multilingual capabilities, lightweight inference, and absence of per-request API charges.

### Vector Database

ChromaDB provides persistent vector storage and semantic retrieval using HNSW with cosine distance.

### Language Model

`openai/gpt-oss-20b`, accessed through the Groq API and integrated using LangChain.

A centralized prompt instructs the model to answer from the retrieved context and indicate when the handbook provides insufficient information.

## Project Structure

```text
techassist-rag/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies.py
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── repositories/
│   ├── services/
│   │   └── rag/
│   │       ├── ingestion.py
│   │       ├── embeddings.py
│   │       ├── vector_store.py
│   │       ├── retriever.py
│   │       ├── prompts.py
│   │       └── pipeline.py
│   └── main.py
├── alembic/
├── data/
│   ├── documents/
│   └── index/
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Installation

### Prerequisites

- Docker and Docker Compose.
- Python 3.12 and uv for local development.
- A Groq API key.
- An authorized copy of *The IT Support Handbook*.

Place the PDF at:

```text
data/documents/data-brief.pdf
```

The source PDF is not distributed with the repository.

### Environment Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Configure your Groq API key, PostgreSQL password and JWT secret.

Generate a secure JWT secret using:

```bash
openssl rand -hex 32
```

Never commit your `.env` file.

### Docker Deployment

Build and start the services:

```bash
docker compose up -d --build
```

Index the technical handbook:

```bash
docker compose exec api python -m app.services.rag.ingestion
```

Indexing is required initially and whenever the source documents or chunking configuration change.

Open the interactive API documentation:

```text
http://localhost:8002/docs
```

### Local Development

Install the dependencies:

```bash
uv sync --locked
```

Start PostgreSQL:

```bash
docker compose up -d db
```

Apply migrations:

```bash
uv run alembic upgrade head
```

Run local document ingestion:

```bash
uv run python -m app.services.rag.ingestion
```

Start FastAPI:

```bash
uv run uvicorn app.main:app --reload --port 8002
```

For local execution, leave `CHROMA_HOST` unset to use the persistent local vector store.

## API Endpoints

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Register a user |
| POST | `/auth/login` | No | Obtain an access token |
| GET | `/auth/me` | Yes | Retrieve current user |
| POST | `/query` | Yes | Ask the RAG assistant |
| GET | `/history` | Yes | Retrieve paginated user history |
| GET | `/history/{query_id}` | Yes | Retrieve query details |
| GET | `/health` | No | Application liveness |

Example query body:

```json
{
    "question": "How should I troubleshoot a network connection problem?"
}
```

Protected endpoints require the following header:

```text
Authorization: Bearer ACCESS_TOKEN
```

## Database and Security

The relational database contains two main tables:

- `users`: identity, hashed password, account status and creation date.
- `queries`: user reference, question, answer, retrieved sources and creation date.

The relationship between users and queries is one-to-many.

Authentication uses short-lived JWT access tokens. User isolation is enforced by filtering history records using the authenticated user's ID.

## Testing

Create a dedicated test database before running integration tests:

```bash
docker compose exec db psql -U techassist -d postgres \
-c "CREATE DATABASE techassist_test;"
```

Skip this command if the test database already exists.

Run automated tests and generate coverage reports:

```bash
uv run python -m pytest tests/ -v \
--cov=app.services \
--cov-report=term-missing \
--cov-report=html \
--cov-fail-under=80
```

### Test Results

| Metric | Result |
|---|---:|
| Unit tests | 13 passed |
| Integration tests | 5 passed |
| Total tests | 18 passed |
| Service coverage | 87.44% |
| Required coverage | 80% |

The HTML coverage report is generated at:

```text
htmlcov/index.html
```

Integration tests use an isolated PostgreSQL database. External LLM calls are mocked to make tests reliable and independent of API availability.

## Limitations and Future Improvements

- Semantic retrieval and prompt instructions do not guarantee factual accuracy.
- Retrieved source references are preserved, but citation accuracy requires further evaluation.
- Semantic thresholds and chunk sizes can be optimized using real IT support questions.
- The current PDF loader uses the deprecated `langchain-community` integration and should be migrated to a maintained alternative.
- Production deployment would benefit from rate limiting, enhanced monitoring and stricter readiness checks.

## Author

**Yassine Maftah**

YouCode — AI Development Project  
January 2027