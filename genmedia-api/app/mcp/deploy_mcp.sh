#!/bin/bash

# GenMedia MCP Server Deployment Script

set -e

# Load configuration from parent directory config
echo "📋 Loading configuration..."

# Store the current directory (app/mcp)
CURRENT_DIR=$(pwd)

# Get the parent directory to access main .env and config
PARENT_DIR=$(dirname $(dirname $(pwd)))

# Load from main .env file
if [ -f "$PARENT_DIR/.env" ]; then
    # Load environment variables, filtering out comments and empty lines
    set -o allexport
    source "$PARENT_DIR/.env"
    set +o allexport
    echo "✅ Loaded environment variables from main .env"
else
    echo "⚠️  No .env file found in parent directory, using defaults"
fi

# Set deployment variables
PROJECT_ID="${GCP_PROJECT_ID:-alchemy-463304}"
REGION="${GCP_LOCATION:-us-central1}"
SERVICE_NAME="genmedia-mcp-server"
REPOSITORY_NAME="genmedia-repo"
IMAGE_NAME="$REGION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY_NAME/$SERVICE_NAME"

echo "🚀 Deploying GenMedia MCP Server..."
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Service: $SERVICE_NAME"
echo "Image: $IMAGE_NAME"
echo ""

# Check if gcloud is authenticated
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | head -n 1 &> /dev/null; then
    echo "❌ Please authenticate with Google Cloud first:"
    echo "gcloud auth login"
    echo "gcloud auth application-default login"
    exit 1
fi

# Set the project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "🔧 Enabling required APIs..."
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable aiplatform.googleapis.com
gcloud services enable storage-component.googleapis.com

# Configure IAM permissions for the Cloud Run service
echo "🔐 Configuring IAM permissions for Cloud Run service..."
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
COMPUTE_SA="$PROJECT_NUMBER-compute@developer.gserviceaccount.com"

# Grant necessary permissions to the default compute service account
echo "Adding AI Platform user role..."
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$COMPUTE_SA" \
    --role="roles/aiplatform.user"

echo "Adding storage object admin role..."
gcloud projects add-iam-policy-binding $PROJECT_ID \
    --member="serviceAccount:$COMPUTE_SA" \
    --role="roles/storage.objectAdmin"

echo "✅ IAM permissions configured"

# Create Artifact Registry repository if it doesn't exist
echo "📦 Creating Artifact Registry repository..."
gcloud artifacts repositories create $REPOSITORY_NAME \
    --repository-format=docker \
    --location=$REGION \
    --description="GenMedia Docker repository" \
    2>/dev/null || echo "Repository already exists or creation failed (this is fine if it already exists)"

# Configure Docker authentication for Artifact Registry
echo "🔐 Configuring Docker authentication..."
gcloud auth configure-docker $REGION-docker.pkg.dev --quiet

# Build and push the container
echo "🏗️  Building container..."

# Copy requirements.txt and app directory from parent to include in build context
echo "📋 Copying requirements.txt and app directory to build context..."
cp "$PARENT_DIR/requirements.txt" ./requirements.txt
cp -r "$PARENT_DIR/app" ./app_copy

# We're already in the app/mcp directory, so build from here
gcloud builds submit --tag $IMAGE_NAME

# Clean up the copied files after build
echo "🧹 Cleaning up build context..."
rm -f ./requirements.txt
rm -rf ./app_copy

if [ $? -ne 0 ]; then
    echo "❌ Container build failed"
    exit 1
fi

echo "☁️  Deploying to Cloud Run..."

# Deploy to Cloud Run
gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --allow-unauthenticated \
    --port 8080 \
    --memory 2Gi \
    --cpu 1 \
    --timeout 900 \
    --set-env-vars "GCP_PROJECT_ID=$PROJECT_ID,GCP_LOCATION=$REGION,GCS_BUCKET_NAME=${GCS_BUCKET_NAME}" \
    --set-env-vars "GEMINI_API_KEY=${GEMINI_API_KEY}" \
    --set-env-vars "SIGNING_SERVICE_ACCOUNT_EMAIL=${SIGNING_SERVICE_ACCOUNT_EMAIL}" \
    --set-env-vars "GENMEDIA_BUCKET=${GENMEDIA_BUCKET}" \
    --set-env-vars "GCS_STAGING_BUCKET=${GCS_STAGING_BUCKET}" \
    --max-instances 10

if [ $? -eq 0 ]; then
    echo "✅ MCP Server deployed successfully!"
    
    # Get the service URL
    SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")
    
    echo ""
    echo "🌐 Service URL: $SERVICE_URL"
    echo "🔗 MCP Endpoint: $SERVICE_URL/mcp"
    echo "❤️  Health Check: $SERVICE_URL/health"
    echo ""
    echo "📋 To test your MCP server:"
    echo "curl $SERVICE_URL/health"
    echo ""
    echo "🔧 Update your agent's MCP_SERVER_URL to:"
    echo "export MCP_SERVER_URL=$SERVICE_URL/mcp"
    
else
    echo "❌ Deployment failed. Please check the output above for errors."
    exit 1
fi
