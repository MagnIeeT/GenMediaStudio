#!/bin/bash

# GenMedia Agent ADK Deployment Script

# Load configuration from config.py
echo "📋 Loading configuration from config.py..."

# Get configuration values from config.py
eval $(python3 -c "
import sys
sys.path.append('.')
from config import *
print(f'export GOOGLE_GENAI_USE_VERTEXAI={GOOGLE_GENAI_USE_VERTEXAI}')
print(f'export GOOGLE_CLOUD_PROJECT={GCP_PROJECT_ID}')
print(f'export GOOGLE_CLOUD_LOCATION={GCP_LOCATION}')
print(f'export AGENT_PATH={AGENT_PATH}')
print(f'export SERVICE_NAME={SERVICE_NAME}')
print(f'export APP_NAME={APP_NAME}')
") GenMedia Agent ADK Deployment Script

# Load environment variables from config (from parent directory)
source ../.env 2>/dev/null || echo "No .env file found, using defaults"

# Set environment variables for ADK deployment
export GOOGLE_GENAI_USE_VERTEXAI=True
export GOOGLE_CLOUD_PROJECT="${GOOGLE_CLOUD_PROJECT:-alchemy-463304}"
export GOOGLE_CLOUD_LOCATION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
export AGENT_PATH="${AGENT_PATH:-.}"
export SERVICE_NAME="${SERVICE_NAME:-genmedia-agent-service}"
export APP_NAME="${APP_NAME:-genmedia-agent-app}"

echo "🚀 Deploying GenMedia Agent using ADK..."
echo "Project: $GOOGLE_CLOUD_PROJECT"
echo "Region: $GOOGLE_CLOUD_LOCATION"
echo "Service Name: $SERVICE_NAME"
echo "App Name: $APP_NAME"
echo "Agent Path: $AGENT_PATH"
echo ""

# Check if ADK is installed
if ! command -v adk &> /dev/null; then
    echo "❌ ADK command not found. Please install the Agent Development Kit first:"
    echo "pip install google-adk-python"
    exit 1
fi

# Check if gcloud is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | head -n 1 &> /dev/null; then
    echo "❌ Please authenticate with Google Cloud first:"
    echo "gcloud auth login"
    echo "gcloud auth application-default login"
    exit 1
fi

# Set the project
gcloud config set project $GOOGLE_CLOUD_PROJECT

echo "🔧 Deploying agent to Cloud Run..."

# Deploy using ADK
adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    --service_name=$SERVICE_NAME \
    --app_name=$APP_NAME \
    --with_ui \
    $AGENT_PATH

if [ $? -eq 0 ]; then
    echo "✅ Agent deployed successfully!"
    echo "🌐 Service URL will be displayed above"
    echo ""
    echo "📋 To test your agent:"
    echo "curl -X POST https://$SERVICE_NAME-$GOOGLE_CLOUD_LOCATION.run.app/chat \\"
    echo "  -H 'Content-Type: application/json' \\"
    echo "  -d '{\"message\": \"Hello, agent!\"}'"
else
    echo "❌ Deployment failed. Please check the output above for errors."
    exit 1
fi
