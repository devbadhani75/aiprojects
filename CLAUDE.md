# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Azure Function (Python 3.11+, Functions runtime v4) that generates a CSV of the top 20 LLMs daily and stores it in Azure Blob Storage. Uses a timer trigger running at midnight UTC (`0 0 0 * * *`).

## Commands

```bash
# Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Test locally (no Azure dependencies needed)
python scripts/test_local.py              # Output to stdout
python scripts/test_local.py -o out.csv   # Save to file
python scripts/test_local.py -n 10        # Limit results

# Run as Azure Function locally (requires Azure Functions Core Tools)
func start

# Deploy to Azure (requires Azure CLI + func CLI)
./scripts/deploy.sh
```

## Architecture

The function has a single timer-triggered entry point (`llm_rankings_timer/`):

- **`__init__.py`** — Function entry point. Orchestrates fetching rankings, generating CSV, and uploading both a latest and timestamped historical copy to blob storage.
- **`llm_data_fetcher.py`** — `LLMDataFetcher` class with a hardcoded `CURATED_LLMS` fallback list. Attempts to scrape LMSYS Chatbot Arena but currently always falls back to the curated list. Rankings are represented as `LLMRanking` dataclasses and serialized via `to_csv()`.
- **`blob_storage.py`** — `BlobStorageClient` wrapper around `azure-storage-blob`. Handles container creation and CSV upload with proper content type.

Data flow: Timer fires → `LLMDataFetcher.get_top_llms()` → `to_csv()` → `BlobStorageClient.upload_csv()` (latest + `history/` timestamped copy).

## Key Configuration

Environment variables (set in `local.settings.json` for local dev, Azure app settings for production):
- `AZURE_STORAGE_CONNECTION_STRING` — Required for blob upload
- `OUTPUT_CONTAINER_NAME` — defaults to `llm-rankings`
- `OUTPUT_BLOB_NAME` — defaults to `top_20_llms.csv`

## Testing Notes

`scripts/test_local.py` uses `importlib` to directly import `llm_data_fetcher.py`, bypassing the `__init__.py` which requires `azure.functions`. This means you can test the data fetching logic without Azure Functions Core Tools installed.
