# AI CV Screener

An AI-powered CV (Curriculum Vitae) processing and analysis system that generates, renders, and indexes CVs for efficient querying.

## Features

- Generate synthetic CVs from structured data using LLMs
- Render CVs to professional PDF format
- Index CVs for semantic search using embeddings
- Query CVs using natural language with Retrieval-Augmented Generation (RAG)
- Web-based UI for interactive CV screening

## Project Structure

```
ai-cv-screener/
├── Makefile
├── README.md
├── deps.txt
├── poetry.lock
├── pyproject.toml
├── requirements.txt
├── scripts/
│   ├── 01_generate_md.py
│   ├── 02_render_pdfs.py
│   ├── 03_build_index.py
│   └── 04_debug_query.py
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── logging_utils.py
│   ├── types.py
│   ├── generation/
│   │   ├── __init__.py
│   │   ├── cv_generator.py
│   │   ├── postprocessor.py
│   │   ├── profile_scaffolder.py
│   │   └── validators.py
│   ├── ingest/
│   │   ├── __init__.py
│   │   ├── chunking.py
│   │   ├── markdown_parse.py
│   │   └── pdf_extract.py
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── lmstudio_client.py
│   │   ├── prompts.py
│   │   ├── qwen3_embedder.py
│   │   └── qwen3_reranker.py
│   ├── rag/
│   │   ├── __init__.py
│   │   └── pipeline.py
│   ├── rendering/
│   │   ├── __init__.py
│   │   ├── markdown_render.py
│   │   └── pdf_renderer.py
│   ├── store/
│   │   ├── __init__.py
│   │   └── chroma_store.py
│   └── ui/
│       ├── __init__.py
│       └── gradio_app.py
├── templates/
│   ├── cv.css
│   └── cv.html.j2
├── test_output/
│   ├── cv_42_4057.md
│   └── cv_42_4509.md
└── tests/
    ├── __init__.py
    ├── test_config.py
    └── test_ingest.py
```

## Setup

### Prerequisites

- Python 3.10-3.12
- [LM Studio](https://lmstudio.ai/) for local LLM inference
- For PDF generation on macOS: `brew install cairo pango gdk-pixbuf libffi`

### Installation

Choose one of the following package managers:

#### Using Poetry (recommended)

```bash
# Install Poetry if not already installed
pip install poetry

# Install dependencies
poetry install

# Activate the virtual environment
poetry shell
```

#### Using uv

```bash
# Install uv if not already installed
pip install uv

# Install dependencies
uv sync
```

### Configuration

1. Copy and configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. Start LM Studio and load the required models:
   - Chat model: `qwen/qwen3-4b-thinking-2507`
   - Embedding model: `Qwen/Qwen3-Embedding-0.6B`
   - Reranker model: `Qwen/Qwen3-Reranker-0.6B`

## Usage

### Using Makefile (Recommended)

The easiest way to use the system is with the provided Makefile:

```bash
# Generate synthetic CVs (default: 30 CVs)
make data

# Render PDFs from Markdown
make pdfs

# Build search index
make index

# Query the CVs (replace "..." with your query)
make query Q="..."

# Launch the Gradio web UI
make ui
```

### Manual Scripts

Alternatively, you can run the scripts directly:

```bash
# Generate Markdown CVs
python scripts/01_generate_md.py [--n NUM_CVS] [--seed RANDOM_SEED]

# Render PDFs from Markdown
python scripts/02_render_pdfs.py

# Build search index
python scripts/03_build_index.py

# Debug queries
python scripts/04_debug_query.py --q "YOUR_QUERY_HERE"

# Run Gradio UI
python -m src.ui.gradio_app
```

## Development

### Testing

Run tests with pytest:
```bash
make test
# or
pytest tests/
```

### Code Quality

Format and lint the code:
```bash
make fmt     # Format code
make lint    # Lint code
```

### Cleaning

```bash
make clean      # Remove cache files
make clean-hard # Remove generated data and index
make reset      # Reset everything including virtual environment
```

## System Architecture

1. **CV Generation**: Synthetic CVs are generated using LLMs based on scaffolded profiles
2. **PDF Rendering**: Markdown CVs are rendered to PDF using WeasyPrint
3. **Ingestion Pipeline**: PDFs are parsed, chunked, and stored with embeddings
4. **Retrieval System**: ChromaDB is used for vector storage and similarity search
5. **RAG Pipeline**: Queries are processed using embedding-based retrieval and LLM-based generation
6. **UI**: Gradio provides a chat interface for interacting with the system

## License

MIT