# Azure Deployment - Quick Reference

## 🚀 5-Minute Quick Start

### Prerequisites Check
```powershell
# 1. Install Azure CLI (if not installed)
winget install Microsoft.AzureCLI

# 2. Login to Azure
az login

# 3. Check if you're in the right directory
cd C:\Users\Riaan\eclipse-workspace\modernmobilz-ai-ecommerce-platform-v1
```

### One-Command Deploy

```powershell
# Run the automated deployment script
.\..\..\deploy-to-azure.ps1 -DBPassword "YourSecurePassword@123"

# Replace "YourSecurePassword@123" with a strong password!
# Password requirements:
#   - At least 8 characters
#   - Include uppercase letters
#   - Include lowercase letters
#   - Include numbers
#   - Include special characters (@, #, $, %, etc.)
```

### What This Does Automatically

✅ Creates Resource Group  
✅ Creates PostgreSQL Database Server  
✅ Creates Database  
✅ Configures Firewall  
✅ Creates App Service Plan  
✅ Creates Web App  
✅ Sets Environment Variables  
✅ Configures Startup Commands  
✅ Enables HTTPS  

---

## 📋 After Deployment

### 1. Deploy Your Code

```powershell
# Option A: GitHub Actions (Recommended - Auto-deploys on push)
cd C:\Users\Riaan\eclipse-workspace\modernmobilz-ai-ecommerce-platform-v1

git add .
git commit -m "Prepare for Azure deployment"
git push origin main

# Then connect GitHub to Azure:
az webapp deployment github-actions add `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --repo YOUR_USERNAME/YOUR_REPO `
    --branch main `
    --runtime python

# Option B: Direct ZIP Deploy
Compress-Archive -Path . -DestinationPath ../deployment.zip

az webapp deployment source config-zip `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --src ../deployment.zip
```

### 2. Update Frontend

**In your HTML file (e.g., dashboard-with-auth.html):**

```javascript
// OLD (localhost)
// const API_URL = 'http://localhost:8000';

// NEW (Azure production)
const API_URL = 'https://modernmobilz-api.azurewebsites.net';
```

### 3. Test Your API

```powershell
# Test backend is working
Invoke-WebRequest -Uri "https://modernmobilz-api.azurewebsites.net/health" -Method GET

# Should return 200 OK
```

---

## 🔗 Your URLs After Deployment

| Component | URL |
|-----------|-----|
| **Backend API** | `https://modernmobilz-api.azurewebsites.net` |
| **Database Host** | `modernmobilz-db.postgres.database.azure.com` |
| **Azure Portal** | `https://portal.azure.com` |
| **View Logs** | Portal → App Services → modernmobilz-api → Monitoring |

---

## 🛠️ Common Management Commands

### View Logs (Real-time)
```powershell
az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api
```

### Stop/Start App
```powershell
# Stop
az webapp stop --resource-group modernmobilz-rg --name modernmobilz-api

# Start
az webapp start --resource-group modernmobilz-rg --name modernmobilz-api
```

### Update Environment Variables
```powershell
az webapp config appsettings set `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --settings FRONTEND_URL="https://your-frontend.azurestaticapps.net"
```

### Scale Up Later
```powershell
# From B1 to S1
az appservice plan update `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api-plan `
    --sku S1
```

### Delete Everything
```powershell
# ⚠️ WARNING: This deletes all resources!
az group delete --resource-group modernmobilz-rg --yes
```

---

## 📊 Costs

| Service | Tier | Price/Month |
|---------|------|-------------|
| App Service Plan | B1 | ~$12.50 |
| PostgreSQL Database | Basic, 1-core | ~$30-50 |
| Static Web Apps | Free | Free |
| **Total** | | **~$50-60** |

---

## 🐛 Troubleshooting

### Problem: "502 Bad Gateway" or "Internal Server Error"

```powershell
# Check logs for errors
az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api

# Common causes:
# 1. Database connection string wrong
# 2. Python dependencies missing
# 3. Startup command incorrect
```

**Fix:**
```powershell
# Verify database connection settings
az webapp config appsettings list --resource-group modernmobilz-rg --name modernmobilz-api

# Check requirements.txt has all dependencies
# Then redeploy
```

### Problem: "Database Connection Refused"

```powershell
# Check firewall rules
az postgres server firewall-rule list `
    --resource-group modernmobilz-rg `
    --server-name modernmobilz-db

# Add your IP if needed
$yourIP = (Invoke-WebRequest -Uri "https://ifconfig.me").Content.Trim()

az postgres server firewall-rule create `
    --resource-group modernmobilz-rg `
    --server-name modernmobilz-db `
    --name "AllowMyIP" `
    --start-ip-address $yourIP `
    --end-ip-address $yourIP
```

### Problem: "CORS error" on Frontend

```powershell
# Add frontend domain to environment
az webapp config appsettings set `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --settings FRONTEND_URL="https://your-app.azurestaticapps.net"

# Then update CORS in your backend code
```

---

## 💡 Pro Tips

### 1. Use Environment Variables, Not Hardcoded Values
```python
import os

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:3000')
```

### 2. Enable Application Insights for Better Monitoring
```powershell
az webapp config appsettings set `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --settings APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=..."
```

### 3. Set Up Auto-Scaling (Production)
```powershell
az autoscale create `
    --resource-group modernmobilz-rg `
    --resource "$AppServiceName-plan" `
    --resource-type "Microsoft.Web/serverfarms" `
    --min-count 1 `
    --max-count 3 `
    --count 2
```

### 4. Use Azure Key Vault for Secrets
```powershell
# Create Key Vault
az keyvault create --resource-group modernmobilz-rg --name modernmobilz-kv

# Store secret
az keyvault secret set --vault-name modernmobilz-kv --name DB-PASSWORD --value "your-password"

# Reference in app
az webapp config appsettings set `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --settings DB_PASSWORD="@Microsoft.KeyVault(VaultName=modernmobilz-kv;SecretName=DB-PASSWORD)"
```

---

## 📚 Full Documentation

For more details, see: **AZURE_DEPLOYMENT_GUIDE.md**

---

## ✅ Deployment Checklist

- [ ] Azure CLI installed
- [ ] Logged into Azure (`az login`)
- [ ] Run deployment script
- [ ] Check logs for errors
- [ ] Test API endpoint
- [ ] Update frontend API URL
- [ ] Deploy frontend code
- [ ] Test end-to-end flow
- [ ] Monitor performance
- [ ] Set up continuous deployment

---

## 🆘 Need Help?

1. **Check Logs**: `az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api`
2. **View Portal**: https://portal.azure.com → Resource Groups → modernmobilz-rg
3. **Read Full Guide**: AZURE_DEPLOYMENT_GUIDE.md
4. **Check Requirements.txt**: Make sure all Python packages are listed

---

**You got this! 🚀**
