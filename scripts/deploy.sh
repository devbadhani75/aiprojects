#!/bin/bash
# Deploy LLM Rankings Azure Function

set -e

RESOURCE_GROUP="${RESOURCE_GROUP:-llm-rankings-rg}"
LOCATION="${LOCATION:-eastus}"
FUNCTION_APP_NAME="${FUNCTION_APP_NAME:-}"

echo "=== LLM Rankings Azure Function Deployment ==="

# Check if Azure CLI is installed
if ! command -v az &> /dev/null; then
    echo "Error: Azure CLI is not installed"
    exit 1
fi

# Check if logged in
if ! az account show &> /dev/null; then
    echo "Please log in to Azure:"
    az login
fi

# Create resource group if it doesn't exist
echo "Creating resource group: $RESOURCE_GROUP"
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none 2>/dev/null || true

# Deploy ARM template
echo "Deploying Azure resources..."
DEPLOYMENT_OUTPUT=$(az deployment group create \
    --resource-group "$RESOURCE_GROUP" \
    --template-file "$(dirname "$0")/../deploy/azuredeploy.json" \
    --query "properties.outputs" \
    --output json)

FUNCTION_APP_NAME=$(echo "$DEPLOYMENT_OUTPUT" | jq -r '.functionAppName.value')
STORAGE_ACCOUNT=$(echo "$DEPLOYMENT_OUTPUT" | jq -r '.storageAccountName.value')

echo "Function App: $FUNCTION_APP_NAME"
echo "Storage Account: $STORAGE_ACCOUNT"

# Deploy function code
echo "Deploying function code..."
cd "$(dirname "$0")/.."
func azure functionapp publish "$FUNCTION_APP_NAME" --python

echo ""
echo "=== Deployment Complete ==="
echo "Function App: $FUNCTION_APP_NAME"
echo "The timer function will run daily at midnight UTC"
echo ""
echo "To trigger manually:"
echo "  az functionapp function invoke -g $RESOURCE_GROUP -n $FUNCTION_APP_NAME --function-name llm_rankings_timer"
echo ""
echo "To view the CSV output:"
echo "  az storage blob download --account-name $STORAGE_ACCOUNT --container-name llm-rankings --name top_20_llms.csv --file top_20_llms.csv"
