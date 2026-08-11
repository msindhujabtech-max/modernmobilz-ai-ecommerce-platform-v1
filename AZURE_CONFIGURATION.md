# Azure Deployment Configuration

## 📋 Pre-Deployment Checklist

### Code Preparation
- [ ] All code committed to GitHub
- [ ] requirements.txt includes all Python packages
- [ ] Procfile configured correctly
- [ ] runtime.txt specifies Python version (e.g., `python-3.11.0`)
- [ ] Backend imports `os` and `dotenv` for environment variables
- [ ] Startup command set to: `gunicorn backend_postgres:app`

### Azure Account
- [ ] Azure account created (free tier available)
- [ ] Azure CLI installed on your machine
- [ ] Logged in to Azure: `az login`
- [ ] Subscription selected: `az account set --subscription "YOUR_ID"`

### Local Testing
- [ ] Backend runs locally: `python backend_postgres.py`
- [ ] Database connection works locally
- [ ] Frontend can connect to local API
- [ ] No hardcoded database credentials in code

---

## 🔐 Environment Variables Reference

### Production (Azure)
```
DB_HOST=modernmobilz-db.postgres.database.azure.com
DB_NAME=modernmobilz
DB_USER=pgadmin@modernmobilz-db
DB_PASSWORD=YourSecurePassword@123
DB_PORT=5432
FLASK_ENV=production
FRONTEND_URL=https://modernmobilz-api.azurewebsites.net
```

### Local Development
```
DB_HOST=localhost
DB_NAME=modernmobilz
DB_USER=postgres
DB_PASSWORD=postgres
DB_PORT=5432
FLASK_ENV=development
FRONTEND_URL=http://localhost:3000
```

---

## 🔧 Azure Resource Names

| Resource | Name | Notes |
|----------|------|-------|
| **Resource Group** | `modernmobilz-rg` | Container for all resources |
| **PostgreSQL Server** | `modernmobilz-db` | Database server |
| **App Service Plan** | `modernmobilz-api-plan` | Hosting plan |
| **Web App** | `modernmobilz-api` | Backend API |
| **Static Web App** | `modernmobilz-web` | Frontend (optional) |
| **Key Vault** | `modernmobilz-kv` | Secrets storage (optional) |

**Cost Estimate:** ~$50-60/month (B1 App Service + Basic PostgreSQL)

---

## 🚀 Step-by-Step Deployment

### Step 1: Prepare Environment
```powershell
# Navigate to project
cd C:\Users\Riaan\eclipse-workspace\modernmobilz-ai-ecommerce-platform-v1

# Verify files exist
Test-Path requirements.txt
Test-Path Procfile
Test-Path backend_postgres.py
```

### Step 2: Run Deployment Script
```powershell
# Execute automated deployment
cd ..
.\deploy-to-azure.ps1 -DBPassword "YourSecurePassword@123"

# Wait for completion (5-10 minutes)
```

### Step 3: Deploy Code
```powershell
# Push to GitHub
git add .
git commit -m "Ready for Azure deployment"
git push origin main

# Connect GitHub Actions
az webapp deployment github-actions add `
    --resource-group modernmobilz-rg `
    --name modernmobilz-api `
    --repo YOUR_USERNAME/YOUR_REPO `
    --branch main `
    --runtime python
```

### Step 4: Verify Deployment
```powershell
# Check logs
az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api

# Test endpoint
$url = "https://modernmobilz-api.azurewebsites.net"
Invoke-WebRequest -Uri "$url/health" -Method GET
```

### Step 5: Update Frontend
- Update `API_URL` in HTML file
- Deploy frontend to Azure Static Web Apps or GitHub Pages

---

## 📊 Azure Portal Navigation

### Access Portal
1. Go to: https://portal.azure.com
2. Sign in with your Azure account
3. Search for "Resource Groups"
4. Click "modernmobilz-rg"

### Monitor Your Application
- **App Service Logs**: App Services → modernmobilz-api → Monitoring → App Service Logs
- **Database Health**: Databases → modernmobilz-db → Monitoring → Metrics
- **Performance**: App Service → Performance → Live Metrics

### Useful Portal Features
| Feature | Path |
|---------|------|
| View Logs | App Services → Logs |
| Edit Settings | App Services → Configuration → Application settings |
| Scale Up | App Services → Scale up (App Service plan) |
| Restart | App Services → Restart |
| SSH Console | App Services → SSH (App Service Editor) |

---

## 🛠️ Common Azure CLI Commands

### List Resources
```powershell
# List all resources
az resource list --resource-group modernmobilz-rg --output table

# List only web apps
az webapp list --resource-group modernmobilz-rg --output table

# List databases
az postgres server list --resource-group modernmobilz-rg --output table
```

### Manage Application
```powershell
# Restart app
az webapp restart --resource-group modernmobilz-rg --name modernmobilz-api

# Stop app
az webapp stop --resource-group modernmobilz-rg --name modernmobilz-api

# Start app
az webapp start --resource-group modernmobilz-rg --name modernmobilz-api

# View settings
az webapp config appsettings list --resource-group modernmobilz-rg --name modernmobilz-api

# Update single setting
az webapp config appsettings set --resource-group modernmobilz-rg --name modernmobilz-api --settings KEY=VALUE
```

### Database Management
```powershell
# Get connection string
az postgres server show --resource-group modernmobilz-rg --name modernmobilz-db --query "fullyQualifiedDomainName" -o tsv

# Create firewall rule
az postgres server firewall-rule create `
    --resource-group modernmobilz-rg `
    --server-name modernmobilz-db `
    --name "AllowYourIP" `
    --start-ip-address "YOUR_IP" `
    --end-ip-address "YOUR_IP"
```

---

## 🔒 Security Configuration

### Enable HTTPS Only (Already Done)
```powershell
az webapp update --resource-group modernmobilz-rg --name modernmobilz-api --https-only true
```

### Set Up Key Vault
```powershell
# Create Key Vault
az keyvault create --resource-group modernmobilz-rg --name modernmobilz-kv

# Add secret
az keyvault secret set --vault-name modernmobilz-kv --name db-password --value "your-password"

# Grant web app access
$webAppPrincipalId = az webapp identity assign --resource-group modernmobilz-rg --name modernmobilz-api --query "principalId" -o tsv

az keyvault set-policy --name modernmobilz-kv --object-id $webAppPrincipalId --secret-permissions get
```

### Configure CORS (If Frontend is Separate)
```python
# In your backend code
from flask_cors import CORS

ALLOWED_ORIGINS = [
    'https://modernmobilz-api.azurewebsites.net',
    'https://your-static-app.azurestaticapps.net',
    'http://localhost:3000'
]

CORS(app, origins=ALLOWED_ORIGINS)
```

---

## 📈 Performance Optimization

### Enable Caching
```powershell
# Add Redis cache (optional - costs extra)
az redis create --resource-group modernmobilz-rg --name modernmobilz-cache --sku basic --vm-size c0
```

### Configure CDN (Optional)
```powershell
# For static files
az cdn profile create --resource-group modernmobilz-rg --name modernmobilz-cdn --sku Standard_Microsoft
```

### Auto-Scaling (Production)
```powershell
# Scale between 1-3 instances based on CPU
az autoscale create `
    --resource-group modernmobilz-rg `
    --resource "$AppServiceName-plan" `
    --resource-type "Microsoft.Web/serverfarms" `
    --min-count 1 `
    --max-count 3 `
    --count 2
```

---

## 🚨 Troubleshooting Guide

### Issue: Deployment Fails
```powershell
# Check logs
az webapp log tail --resource-group modernmobilz-rg --name modernmobilz-api

# Look for:
# - Python syntax errors
# - Missing dependencies
# - Import errors
```

### Issue: Database Won't Connect
```powershell
# Verify settings
az webapp config appsettings list --resource-group modernmobilz-rg --name modernmobilz-api

# Test locally first
# Then check firewall rules
az postgres server firewall-rule list --resource-group modernmobilz-rg --server-name modernmobilz-db
```

### Issue: 502 Bad Gateway
```powershell
# Restart app
az webapp restart --resource-group modernmobilz-rg --name modernmobilz-api

# Check if app is running
az webapp show --resource-group modernmobilz-rg --name modernmobilz-api --query "state" -o tsv
```

### Issue: CORS Errors
```python
# Update your backend to include frontend domain
import os
from flask_cors import CORS

frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:3000')
CORS(app, origins=[frontend_url, 'http://localhost:3000'])
```

---

## 💾 Backup & Disaster Recovery

### Database Backups (Automatic)
- Azure PostgreSQL automatically backs up daily
- Backups retained for 7 days (configurable)
- Automatic geo-redundancy available (costs extra)

### Manual Backup
```powershell
# Export database using pg_dump (if psql installed)
$connectionString = "postgresql://pgadmin:PASSWORD@modernmobilz-db.postgres.database.azure.com:5432/modernmobilz"
# pg_dump $connectionString > backup.sql
```

### Restore from Backup
- Use Azure Portal → PostgreSQL Server → Backups
- Select restore point
- Create new server from backup

---

## 📞 Support Resources

### Official Documentation
- [Azure App Service](https://docs.microsoft.com/azure/app-service/)
- [Azure Database for PostgreSQL](https://docs.microsoft.com/azure/postgresql/)
- [Azure CLI Reference](https://docs.microsoft.com/cli/azure/)

### Contact Support
- Azure Support Portal: https://portal.azure.com → Help + Support
- Stack Overflow: Tag `azure` and `postgresql`
- Microsoft Learn: https://learn.microsoft.com/en-us/azure/

---

## ✨ Quick Summary

**Your ModernMobilz on Azure will have:**
- ✅ Scalable Python backend
- ✅ Managed PostgreSQL database
- ✅ Automatic HTTPS/SSL
- ✅ Auto-backups
- ✅ 99.95% uptime SLA
- ✅ Global CDN ready
- ✅ Monitoring & logging

**Monthly Cost:** ~$50-60

**Ready to Deploy? Start here:**
```powershell
.\deploy-to-azure.ps1 -DBPassword "YourSecurePassword@123"
```

---

**Last Updated:** August 2026  
**Status:** Ready for Production ✅
