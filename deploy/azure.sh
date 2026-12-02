#!/bin/bash
# Deploy the demo to Azure Container Apps. NOT TESTED YET: needs `az login` first.
# Usage: ./deploy/azure.sh   (run from the repo root)
set -eu
RG=${RG:-rg-canlab}
APP=${APP:-canlab-demo}
LOC=${LOC:-swedencentral}
az group create --name "$RG" --location "$LOC" -o none
# Builds the Containerfile in Azure (no local Docker needed) and gives a public https URL.
az containerapp up --name "$APP" --resource-group "$RG" --location "$LOC" \
  --source . --ingress external --target-port 8080
az containerapp show -n "$APP" -g "$RG" --query properties.configuration.ingress.fqdn -o tsv
