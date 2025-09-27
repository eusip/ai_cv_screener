# AI CV Screener

An AI-powered CV (Curriculum Vitae) processing and analysis system that generates, renders, and indexes CVs for efficient querying.

## Features

- Generate CVs from structured data
- Render CVs to PDF format
- Index CVs for semantic search
- Query CVs using natural language
- Web-based UI for interaction

## Project Structure

```
ai-cv-screener/
├── .env.example
├── .gitignore
├── Makefile
├── README.md
├── pyproject.toml
├── requirements.lock
├── templates/
│   ├── cv.html.j2
│   └── cv.css
├── data/
│   ├── md/                     # generated Markdown CVs
│   ├── pdf/                    # generated PDF CVs
│   └── img/                    # (unused per plan; keep for completeness)
├── var/
│   └── chroma/                 # ChromaDB persistent store
├── scripts/
│   ├── 01_generate_md.py
│   ├── 02_render_pdfs.py
│   ├── 03_build_index.py
│   └── 04_debug_query.py
├── src/
│   ├── config.py
│   ├── logging_utils.py
│   ├── types.py
│   ├── llm/
│   │   ├── lmstudio_client.py
│   │   ├── prompts.py
│   │   ├── qwen3_embedder.py
│   │   └── qwen3_reranker.py
│   ├── generation/
│   │   ├── profile_scaffolder.py
│   │   ├── cv_generator.py
│   │   └── validators.py
│   ├── rendering/
│   │   ├── markdown_render.py
│   │   └── pdf_renderer.py
│   ├── ingest/
│   │   ├── pdf_extract.py
│   │   ├── markdown_parse.py
│   │   └── chunking.py
│   ├── store/
│   │   └── chroma_store.py
│   ├── rag/
│   │   └── pipeline.py
│   └── ui/
│       ├── gradio_app.py
│       ├── chainlit_app.py
│       └── streamlit_app.py
└── tests/
    ├── test_config.py
    ├── test_embedding_dims.py
    ├── test_chunking.py
    ├── test_store_roundtrip.py
    └── test_pipeline_smoke.py
```

## Setup

1. Install dependencies:
   ```bash
   poetry install
   ```

2. Copy and configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

## Usage

Run the different components using the provided scripts:

```bash
# Generate Markdown CVs
python scripts/01_generate_md.py

# Render PDFs from Markdown
python scripts/02_render_pdfs.py

# Build search index
python scripts/03_build_index.py

# Debug queries
python scripts/04_debug_query.py
```

Or use the web UI:
```bash
# Run Gradio UI
python src/ui/gradio_app.py
```

## Development

Run tests:
```bash
pytest tests/
```

## License

MIT