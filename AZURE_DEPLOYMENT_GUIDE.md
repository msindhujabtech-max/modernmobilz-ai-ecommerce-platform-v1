# Azure Deployment Guide - ModernMobilz E-Commerce Platform

## 🚀 Deploy to Azure in Easy Steps

This guide walks you through deploying your ModernMobilz e-commerce platform to Microsoft Azure.

---

## 📋 Prerequisites

Before you start, ensure you have:

- ✅ An **Azure Account** (free tier available: https://azure.microsoft.com/en-us/free/)
- ✅ **Azure CLI** installed (Windows: `choco install azure-cli` or download from https://aka.ms/installazurecliwindows)
- ✅ Git and your code pushed to GitHub
- ✅ Python 3.9+ (for local testing)
- ✅ Your `requirements.txt` file ready

### Check Installation

```powershell
# Verify installations
az version
git --version
python --version
```

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        Azure Portal                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────┐         ┌──────────────────────────┐ │
│  │   Static Web     │         │   App Service            │ │
│  │   Apps           │         │   (Backend API)          │ │
│  │ (Frontend)       │◄───────►│   Python Flask/FastAPI   │ │
│  └──────────────────┘         └──────────────────────────┘ │
│           │                            │                   │
│           │                            ▼                   │
│           │                   ┌──────────────────┐         │
│           │                   │  App Settings    │         │
│           │                   │  - Env Variables │         │
│           │                   │  - DB Connection │         │
│           │                   └──────────────────┘         │
│           │                            │                   │
│           └────────────────┬───────────┘                   │
│                           ▼                                │
│                  ┌──────────────────────────┐              │
│                  │ Azure Database for      │              │
│                  │ PostgreSQL              │              │
│                  │ - Auto backups          │              │
│                  │ - High availability     │              │
│                  └──────────────────────────┘              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 📝 Step 1: Set Up Azure CLI

### 1.1 Install Azure CLI

**Windows:**
```powershell
# Option 1: Using Chocolatey
choco install azure-cli

# Option 2: Download installer
# https://aka.ms/installazurecliwindows

# Option 3: Using Windows Package Manager
winget install Microsoft.AzureCLI
```

### 1.2 Login to Azure

```powershell
az login
```

This opens your browser. Sign in with your Azure account.

### 1.3 Set Your Subscription (Optional)

```powershell
# List available subscriptions
az account list --output table

# Set subscription
az account set --subscription "YOUR_SUBSCRIPTION_ID"
```

---

## 🔧 Step 2: Prepare Your Code

### 2.1 Update Backend for Azure

Edit your `backend_postgres.py` to use environment variables:

```python
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Azure-friendly database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'modernmobilz'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres'),
    'port': int(os.getenv('DB_PORT', 5432))
}

# CORS for production
# Update with your Azure domain
ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:8000',
    os.getenv('FRONTEND_URL', 'http://localhost:3000')
]
```

### 2.2 Create `.env.production` (Don't commit!)

```
DB_HOST=modernmobilz-db.postgres.database.azure.com
DB_NAME=modernmobilz
DB_USER=pgadmin@modernmobilz-db
DB_PASSWORD=YourSecurePassword@123
DB_PORT=5432
FRONTEND_URL=https://yourapp.azurestaticapps.net
```

### 2.3 Verify requirements.txt

```powershell
# Make sure you're in the right directory
cd C:\Users\Riaan\eclipse-workspace\modernmobilz-ai-ecommerce-platform-v1

# Check requirements.txt exists
Get-Content requirements.txt
```

**Required packages:**
```
flask==2.3.0
psycopg2-binary==2.9.6
python-dotenv==1.0.0
gunicorn==21.2.0
flask-cors==4.0.0
```

If missing, create/update it:
```powershell
pip freeze > requirements.txt
```

### 2.4 Verify Procfile

Create `Procfile` in your project root:

```
web: gunicorn backend_postgres:app
release: python migrate_to_postgres.py
```

---

## 💾 Step 3: Create Resource Group & Database

### 3.1 Create Azure Resource Group

```powershell
# Set variables
$resourceGroup = "modernmobilz-rg"
$location = "eastus"  # or your preferred region
$dbServerName = "modernmobilz-db"
$appServiceName = "modernmobilz-api"

# Create resource group
az group create `
    --name $resourceGroup `
    --location $location

echo "✅ Resource group created: $resourceGroup"
```

### 3.2 Create Azure Database for PostgreSQL

```powershell
# Create PostgreSQL server
az postgres server create `
    --resource-group $resourceGroup `
    --name $dbServerName `
    --location $location `
    --admin-user pgadmin `
    --admin-password "YourSecurePassword@123" `
    --sku-name B_Gen5_1 `
    --storage-size 51200 `
    --version 11

# Note: Replace password with a strong one!
echo "✅ PostgreSQL server created"
```

### 3.3 Create Database

```powershell
# Create database
az postgres db create `
    --resource-group $resourceGroup `
    --server-name $dbServerName `
    --name modernmobilz

echo "✅ Database 'modernmobilz' created"
```

### 3.4 Configure Firewall

```powershell
# Allow Azure services
az postgres server firewall-rule create `
    --resource-group $resourceGroup `
    --server-name $dbServerName `
    --name "AllowAzureServices" `
    --start-ip-address "0.0.0.0" `
    --end-ip-address "0.0.0.0"

# Allow your IP (for local testing)
# Get your IP: (Invoke-WebRequest -Uri "https://ifconfig.me").Content.Trim()
$yourIP = "YOUR_IP_ADDRESS"

az postgres server firewall-rule create `
    --resource-group $resourceGroup `
    --server-name $dbServerName `
    --name "AllowYourIP" `
    --start-ip-address $yourIP `
    --end-ip-address $yourIP

echo "✅ Firewall configured"
```

### 3.5 Get Database Connection String

```powershell
# Get connection details
$dbHost = "$dbServerName.postgres.database.azure.com"
$dbUser = "pgadmin@$dbServerName"

echo "Database Connection Details:"
echo "Host: $dbHost"
echo "User: $dbUser"
echo "Password: YourSecurePassword@123"
echo "Database: modernmobilz"
echo "Port: 5432"

# You'll need these for environment variables!
```

---

## 🐍 Step 4: Create App Service

### 4.1 Create App Service Plan

```powershell
$appServicePlan = "modernmobilz-plan"

# Create App Service Plan (Free tier)
az appservice plan create `
    --name $appServicePlan `
    --resource-group $resourceGroup `
    --sku B1 `
    --is-linux

echo "✅ App Service Plan created"
```

### 4.2 Create Web App

```powershell
# Create web app
az webapp create `
    --resource-group $resourceGroup `
    --plan $appServicePlan `
    --name $appServiceName `
    --runtime "python|3.11"

echo "✅ Web App created: $appServiceName"
```

### 4.3 Configure App Settings

```powershell
# Set environment variables
az webapp config appsettings set `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --settings `
        DB_HOST="$dbServerName.postgres.database.azure.com" `
        DB_NAME="modernmobilz" `
        DB_USER="pgadmin@$dbServerName" `
        DB_PASSWORD="YourSecurePassword@123" `
        DB_PORT="5432" `
        FRONTEND_URL="https://$appServiceName.azurewebsites.net" `
        FLASK_ENV="production" `
        SCM_DO_BUILD_DURING_DEPLOYMENT="true"

echo "✅ App settings configured"
```

### 4.4 Enable Runtime Startup

```powershell
# Configure startup command
az webapp config set `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --startup-file "gunicorn backend_postgres:app"

echo "✅ Startup command configured"
```

---

## 📦 Step 5: Deploy Backend

### 5.1 Connect GitHub Repository

```powershell
# Enable GitHub deployment
az webapp deployment github-actions add `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --repo "YOUR_USERNAME/YOUR_REPO" `
    --branch main `
    --runtime python

# Follow prompts to authenticate with GitHub
```

### 5.2 Manual Deployment (Alternative)

```powershell
# If automatic doesn't work, deploy from ZIP

# 1. Create deployment package
cd C:\Users\Riaan\eclipse-workspace\modernmobilz-ai-ecommerce-platform-v1
Compress-Archive -Path . -DestinationPath ../deployment.zip

# 2. Deploy to Azure
az webapp deployment source config-zip `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --src ../deployment.zip

echo "✅ Deployment complete"
```

### 5.3 Check Deployment Status

```powershell
# View deployment logs
az webapp log tail `
    --resource-group $resourceGroup `
    --name $appServiceName

# Get webapp URL
$webappUrl = "https://$appServiceName.azurewebsites.net"
echo "🎉 Your API is live at: $webappUrl"
```

---

## 🌐 Step 6: Deploy Frontend

### 6.1 Create Static Web App

```powershell
$staticAppName = "modernmobilz-web"

# Create Static Web App
az staticwebapp create `
    --name $staticAppName `
    --resource-group $resourceGroup `
    --location "eastus" `
    --app-artifact-location "." `
    --source "https://github.com/YOUR_USERNAME/YOUR_REPO"

echo "✅ Static Web App created"
```

### 6.2 Update Frontend API URL

Edit your HTML file to use the Azure backend:

**In `dashboard-with-auth.html`:**
```javascript
// Production Azure URL
const API_URL = 'https://modernmobilz-api.azurewebsites.net';
// or
const API_URL = process.env.REACT_APP_API_URL || 'https://modernmobilz-api.azurewebsites.net';
```

### 6.3 Deploy Frontend Files

```powershell
# Copy HTML files to a web directory
$htmlFiles = @("dashboard-with-auth.html", "ecommerce-dashboard.html")
foreach ($file in $htmlFiles) {
    Copy-Item -Path $file -Destination ../www/
}

# Compress for upload
cd ../www
Compress-Archive -Path . -DestinationPath ../frontend.zip

# Deploy
az staticwebapp linkedbackend connect `
    --resource-group $resourceGroup `
    --name $staticAppName `
    --backend-resource-id "/subscriptions/{subId}/resourceGroups/$resourceGroup/providers/Microsoft.Web/sites/$appServiceName" `
    --backend-region $location

echo "✅ Frontend deployed"
```

---

## 🔗 Step 7: Connect Backend & Frontend

### 7.1 Update CORS Settings

```powershell
# Get Static Web App URL
$staticAppUrl = (az staticwebapp show --resource-group $resourceGroup --name $staticAppName --query "defaultHostname" -o tsv)
echo "Static Web App URL: https://$staticAppUrl"

# Update backend CORS to accept frontend URL
az webapp config set `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --generic-configurations '{"CORS": "https://$staticAppUrl,https://localhost:3000"}'
```

### 7.2 Update Frontend API URL

Update your frontend configuration to use the deployed backend:

```javascript
// In dashboard-with-auth.html
const API_URL = 'https://modernmobilz-api.azurewebsites.net';
```

---

## ✅ Verification Checklist

### Database Verification

```powershell
# Test database connection
$dbConnectionString = "postgresql://pgadmin@modernmobilz-db:YourSecurePassword@123@modernmobilz-db.postgres.database.azure.com:5432/modernmobilz"

# From your local machine (requires psql installed)
psql $dbConnectionString -c "\dt"
```

### Backend Verification

```powershell
# Test backend API
$backendUrl = "https://modernmobilz-api.azurewebsites.net"

# Test endpoint
Invoke-WebRequest -Uri "$backendUrl/api/health" -Method GET

# Should return 200 OK with response
```

### Frontend Verification

```powershell
# Access frontend
# https://your-static-app.azurestaticapps.net
```

---

## 🔐 Security Best Practices

### 1. Secure Passwords

```powershell
# Never hardcode passwords!
# Use Azure Key Vault

# Create Key Vault
az keyvault create `
    --resource-group $resourceGroup `
    --name modernmobilz-kv

# Store secrets
az keyvault secret set `
    --vault-name modernmobilz-kv `
    --name DBPassword `
    --value "YourSecurePassword@123"

# Reference in app settings
az webapp config appsettings set `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --settings DB_PASSWORD="@Microsoft.KeyVault(VaultName=modernmobilz-kv;SecretName=DBPassword)"
```

### 2. Enable HTTPS Only

```powershell
az webapp update `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --https-only true

echo "✅ HTTPS enforced"
```

### 3. Configure Managed Identity

```powershell
# Enable managed identity
az webapp identity assign `
    --resource-group $resourceGroup `
    --name $appServiceName

echo "✅ Managed identity enabled"
```

---

## 📊 Monitoring & Logs

### View Application Logs

```powershell
# Real-time logs
az webapp log tail `
    --resource-group $resourceGroup `
    --name $appServiceName

# Save logs to file
az webapp log download `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --log-file logs.zip
```

### Check App Health

```powershell
# Get app status
az webapp show `
    --resource-group $resourceGroup `
    --name $appServiceName `
    --query "state" -o tsv

# Should output: "Running"
```

### Monitor Database

```powershell
# Get database metrics
az monitor metrics list `
    --resource "/subscriptions/{subId}/resourceGroups/$resourceGroup/providers/Microsoft.DBforPostgreSQL/servers/$dbServerName" `
    --metric cpu_percent `
    --interval PT1M `
    --aggregation Average
```

---

## 🔄 Continuous Deployment (GitHub Actions)

### Create Workflow File

Create `.github/workflows/azure-deploy.yml`:

```yaml
name: Deploy to Azure

on:
  push:
    branches: [ main, develop ]

env:
  AZURE_RESOURCE_GROUP: modernmobilz-rg
  AZURE_WEBAPP: modernmobilz-api

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Azure Login
        uses: azure/login@v1
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}
      
      - name: Deploy to App Service
        uses: azure/webapps-deploy@v2
        with:
          app-name: ${{ env.AZURE_WEBAPP }}
          resource-group-name: ${{ env.AZURE_RESOURCE_GROUP }}
          startup-command: "gunicorn backend_postgres:app"
```

### Set GitHub Secrets

1. Go to GitHub → Settings → Secrets → New repository secret
2. Add: `AZURE_CREDENTIALS`
3. Value: (Get from `az ad sp create-for-rbac` output)

---

## 🚀 Complete Deployment Script

Save as `deploy-to-azure.ps1`:

```powershell
# Complete Azure Deployment Script
param(
    [string]$ResourceGroup = "modernmobilz-rg",
    [string]$Location = "eastus",
    [string]$DBServerName = "modernmobilz-db",
    [string]$AppServiceName = "modernmobilz-api",
    [string]$DBPassword = "YourSecurePassword@123"
)

Write-Host "🚀 Starting Azure deployment..."

# 1. Create Resource Group
Write-Host "1️⃣  Creating Resource Group..."
az group create --name $ResourceGroup --location $Location

# 2. Create PostgreSQL Server
Write-Host "2️⃣  Creating PostgreSQL Server..."
az postgres server create `
    --resource-group $ResourceGroup `
    --name $DBServerName `
    --admin-user pgadmin `
    --admin-password $DBPassword `
    --sku-name B_Gen5_1 `
    --storage-size 51200 `
    --version 11

# 3. Create Database
Write-Host "3️⃣  Creating Database..."
az postgres db create `
    --resource-group $ResourceGroup `
    --server-name $DBServerName `
    --name modernmobilz

# 4. Create App Service Plan
Write-Host "4️⃣  Creating App Service Plan..."
az appservice plan create `
    --name "$AppServiceName-plan" `
    --resource-group $ResourceGroup `
    --sku B1 `
    --is-linux

# 5. Create Web App
Write-Host "5️⃣  Creating Web App..."
az webapp create `
    --resource-group $ResourceGroup `
    --plan "$AppServiceName-plan" `
    --name $AppServiceName `
    --runtime "python|3.11"

# 6. Configure App Settings
Write-Host "6️⃣  Configuring App Settings..."
az webapp config appsettings set `
    --resource-group $ResourceGroup `
    --name $AppServiceName `
    --settings `
        DB_HOST="$DBServerName.postgres.database.azure.com" `
        DB_NAME="modernmobilz" `
        DB_USER="pgadmin@$DBServerName" `
        DB_PASSWORD=$DBPassword `
        DB_PORT="5432" `
        FLASK_ENV="production"

Write-Host "✅ Deployment complete!"
Write-Host "📍 Backend URL: https://$AppServiceName.azurewebsites.net"
Write-Host "🔗 Database Host: $DBServerName.postgres.database.azure.com"
```

Run it:
```powershell
.\deploy-to-azure.ps1 -ResourceGroup "modernmobilz-rg" -Location "eastus" -DBPassword "YourSecurePassword@123"
```

---

## 📱 Quick Troubleshooting

### Problem: "Deployment failed"
```powershell
# Check logs
az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api

# Check startup command
az webapp config show --resource-group modernmobilz-rg --name modernmobilz-api
```

### Problem: "Database connection error"
```powershell
# Verify firewall rule
az postgres server firewall-rule list --resource-group modernmobilz-rg --server-name modernmobilz-db

# Verify environment variables
az webapp config appsettings list --resource-group modernmobilz-rg --name modernmobilz-api
```

### Problem: "CORS error in frontend"
```powershell
# Check CORS configuration
# Add frontend domain to environment variables
az webapp config appsettings set `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --settings FRONTEND_URL="https://your-frontend.azurestaticapps.net"
```

---

## 💰 Cost Optimization

### Recommended Configuration for Low Cost:

```powershell
# App Service Plan: B1 tier (~$12.50/month)
# PostgreSQL: Basic tier, 1-core (~$30-50/month)
# Static Web Apps: Free tier
# Total: ~$50-60/month
```

### Scale Up Later

```powershell
# When ready to scale
az appservice plan update `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api-plan `
    --sku S1
```

---

## 🎯 Next Steps

1. ✅ Set up Azure account
2. ✅ Run deployment script
3. ✅ Test backend API
4. ✅ Deploy frontend
5. ✅ Configure domain (optional)
6. ✅ Set up monitoring
7. ✅ Enable auto-scaling (production)

---

## 📚 Useful Resources

- [Azure App Service Documentation](https://docs.microsoft.com/en-us/azure/app-service/)
- [Azure Database for PostgreSQL](https://docs.microsoft.com/en-us/azure/postgresql/)
- [Azure Static Web Apps](https://docs.microsoft.com/en-us/azure/static-web-apps/)
- [Azure CLI Reference](https://docs.microsoft.com/en-us/cli/azure/reference-index)
- [Azure Pricing Calculator](https://azure.microsoft.com/en-us/pricing/calculator/)

---

## 🆘 Support

Need help?
- Check Azure Portal: https://portal.azure.com
- View logs in App Service → Monitoring → App Service logs
- Search error messages in Azure documentation
- Contact Azure Support (paid accounts)

---

**Happy Deploying! 🚀**

*Last Updated: August 2026*
