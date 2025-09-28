# ===== Config =====
PM ?= uv                 # choose: uv | poetry
PY ?= 3.11

ifeq ($(PM),poetry)
  RUN = poetry run
  VENV_CREATE = poetry env use $(PY) || true
else
  RUN = uv run
  VENV_CREATE = uv venv -p $(PY) || true
endif

ENV_FILE := .env
ENV_EXAMPLE := .env.example

.PHONY: help setup env lock export sync data pdfs index query ui fmt lint test clean clean-hard reset macos-prereqs doctor

help:
	@echo "Usage: make <target> [PM=uv|poetry]"
	@echo "Core: setup env data pdfs index query ui"
	@echo "Dev: fmt lint test clean clean-hard reset macos-prereqs doctor"

setup: env
	@$(VENV_CREATE)
ifeq ($(PM),uv)
	@if [ -f requirements.lock ]; then \
		echo "Using requirements.lock with uv"; \
		uv pip sync -p $(PY) requirements.lock ; \
	else \
		echo "No requirements.lock found, using uv sync"; \
		uv sync -p $(PY) ; \
	fi
else
	poetry install --sync
endif

env:
	@test -f $(ENV_FILE) || cp $(ENV_EXAMPLE) $(ENV_FILE) || true
	@echo "Using $(PM). Environment file: $(ENV_FILE)"

lock:
ifeq ($(PM),poetry)
	poetry lock --no-update
else
	uv lock
endif

export:
	poetry export -f requirements.txt --without-hashes -o requirements.lock

sync:
ifeq ($(PM),poetry)
	poetry install --sync
else
	@if [ -f requirements.lock ]; then uv pip sync -p $(PY) requirements.lock; else uv sync -p $(PY); fi
endif

data:
	$(RUN) python scripts/01_generate_md.py --n $${NUM_CVS:-30} --seed $${RANDOM_SEED:-42}

pdfs:
	$(RUN) python scripts/02_render_pdfs.py

index:
	$(RUN) python scripts/03_build_index.py

query:
	@test -n "$(Q)" || (echo "Provide a query via Q='...'" && exit 1)
	$(RUN) python scripts/04_debug_query.py --q "$(Q)"

ui:
	$(RUN) python -m src.ui.gradio_app

fmt:
	$(RUN) ruff format .

lint:
	$(RUN) ruff check --fix .

test:
	$(RUN) pytest -q

clean:
	@find . -name "__pycache__" -type d -prune -exec rm -rf {} +
	@find . -name ".pytest_cache" -type d -prune -exec rm -rf {} +
	@rm -rf .ruff_cache

clean-hard: clean
	@rm -rf var/chroma
	@rm -rf data/pdf/*.pdf
	@rm -rf data/md/*.md

reset: clean-hard
	@rm -rf .venv
	@echo "Reset complete. Run 'make setup [PM=uv|poetry]' again."

macos-prereqs:
	@echo "Installing WeasyPrint deps via Homebrew..."
	@brew install cairo pango gdk-pixbuf libffi || true
	@echo "If fonts break, also: brew install harfbuzz fribidi"

doctor:
	$(RUN) python - <<'PY'
	import os, sys
	print("Python:", sys.version)
	try:
	    import torch
	    print("Torch:", torch.__version__)
	    print("MPS available:", getattr(getattr(torch.backends, "mps", None), "is_available", lambda: False)())
	except Exception as e:
	    print("Torch check failed:", e)
	try:
	    import transformers as t
	    print("Transformers:", t.__version__)
	except Exception as e:
	    print("Transformers check failed:", e)
	try:
	    import chromadb
	    print("Chroma:", chromadb.__version__)
	except Exception as e:
	    print("Chroma check failed:", e)
	print("INFERENCE_DEVICE =", os.getenv("INFERENCE_DEVICE"))
	PY