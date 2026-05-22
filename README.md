# LLM Rankings Service

An Azure Function that generates a CSV of the top 20 LLMs, updated every 24 hours.

## Architecture

- **Azure Function** with Timer Trigger (runs daily at midnight UTC)
- **Azure Blob Storage** for CSV output
- **Application Insights** for monitoring

## Project Structure

```
discover_agentic/
├── llm_rankings_timer/          # Azure Function
│   ├── __init__.py              # Function entry point
│   ├── function.json            # Timer trigger config
│   ├── llm_data_fetcher.py      # LLM data retrieval
│   └── blob_storage.py          # Azure Storage client
├── deploy/
│   └── azuredeploy.json         # ARM template
├── scripts/
│   ├── test_local.py            # Local testing
│   └── deploy.sh                # Deployment script
├── host.json                    # Azure Functions host config
├── local.settings.json          # Local dev settings
└── requirements.txt             # Python dependencies
```

## Local Development

### Prerequisites

- Python 3.11+
- Azure Functions Core Tools
- Azure CLI (for deployment)

### Setup

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Test Locally

```bash
# Output to stdout
python scripts/test_local.py

# Save to file
python scripts/test_local.py -o output.csv

# Limit results
python scripts/test_local.py -n 10
```

### Run Function Locally

```bash
func start
```

## Deployment

### Quick Deploy

```bash
./scripts/deploy.sh
```

### Manual Deploy

```bash
# Login to Azure
az login

# Create resource group
az group create --name llm-rankings-rg --location eastus

# Deploy infrastructure
az deployment group create \
    --resource-group llm-rankings-rg \
    --template-file deploy/azuredeploy.json

# Deploy function code
func azure functionapp publish <function-app-name> --python
```

## Configuration

Environment variables (set in Azure or local.settings.json):

| Variable | Description | Default |
|----------|-------------|---------|
| `AZURE_STORAGE_CONNECTION_STRING` | Storage account connection string | Required |
| `OUTPUT_CONTAINER_NAME` | Blob container name | `llm-rankings` |
| `OUTPUT_BLOB_NAME` | Output CSV filename | `top_20_llms.csv` |

## Output

The CSV contains the following columns:

- `rank` - Position in the rankings
- `name` - Model name
- `provider` - Company/organization
- `model_type` - Text, Multimodal, etc.
- `parameters` - Model size
- `release_date` - Release date (YYYY-MM)
- `arena_score` - LMSYS Arena score (if available)
- `category` - Proprietary or Open Source
- `last_updated` - Timestamp of last update

## Monitoring

View logs in Azure Portal under:
- Function App > Monitor > Logs
- Application Insights > Logs
