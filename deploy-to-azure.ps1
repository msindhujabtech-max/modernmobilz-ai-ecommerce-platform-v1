#!/usr/bin/env pwsh
<#
.SYNOPSIS
    ModernMobilz Azure Deployment Script
    
.DESCRIPTION
    Automated deployment of ModernMobilz to Azure
    Creates all necessary resources and configures the application
    
.PARAMETER ResourceGroup
    Name of Azure Resource Group (default: modernmobilz-rg)
    
.PARAMETER Location
    Azure region (default: eastus)
    
.PARAMETER DBPassword
    PostgreSQL admin password (required for security)
    
.EXAMPLE
    .\deploy-to-azure.ps1 -DBPassword "YourSecurePassword@123"
    
.EXAMPLE
    .\deploy-to-azure.ps1 -ResourceGroup "my-rg" -Location "westus" -DBPassword "SecurePass@123"
#>

param(
    [string]$ResourceGroup = "modernmobilz-rg",
    [string]$Location = "eastus",
    [string]$DBPassword = "",
    [string]$DBServerName = "modernmobilz-db",
    [string]$AppServiceName = "modernmobilz-api",
    [string]$StaticAppName = "modernmobilz-web"
)

# Colors for output
$SuccessColor = "Green"
$WarningColor = "Yellow"
$ErrorColor = "Red"
$InfoColor = "Cyan"

# Validation
function Test-Prerequisites {
    Write-Host "🔍 Checking prerequisites..." -ForegroundColor $InfoColor
    
    # Check Azure CLI
    $azCli = az version 2>$null
    if (!$azCli) {
        Write-Host "❌ Azure CLI not installed! Please install it first." -ForegroundColor $ErrorColor
        Write-Host "   Download: https://aka.ms/installazurecliwindows" -ForegroundColor $WarningColor
        exit 1
    }
    
    # Check Azure login
    $azAccount = az account show 2>$null
    if (!$azAccount) {
        Write-Host "⚠️  Not logged into Azure. Attempting login..." -ForegroundColor $WarningColor
        az login
    }
    
    Write-Host "✅ Prerequisites verified" -ForegroundColor $SuccessColor
    Write-Host ""
}

# Validate password
function Test-Password {
    if ([string]::IsNullOrEmpty($DBPassword)) {
        Write-Host "❌ Database password is required!" -ForegroundColor $ErrorColor
        Write-Host "   Usage: .\deploy-to-azure.ps1 -DBPassword 'YourSecurePassword@123'" -ForegroundColor $WarningColor
        exit 1
    }
    
    if ($DBPassword.Length -lt 8) {
        Write-Host "❌ Password must be at least 8 characters!" -ForegroundColor $ErrorColor
        exit 1
    }
    
    if ($DBPassword -notmatch '[A-Z]' -or $DBPassword -notmatch '[0-9]' -or $DBPassword -notmatch '[@!#$%^&*]') {
        Write-Host "⚠️  Password should contain uppercase, numbers, and special characters for security." -ForegroundColor $WarningColor
        Write-Host "   Continuing anyway..." -ForegroundColor $WarningColor
    }
}

# Function to show progress
function Show-Step {
    param([string]$Number, [string]$Title)
    Write-Host ""
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $InfoColor
    Write-Host "$Number  $Title" -ForegroundColor $InfoColor
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $InfoColor
}

# Main deployment
function Deploy-ToAzure {
    Test-Prerequisites
    Test-Password
    
    Show-Step "1️⃣" "Creating Resource Group"
    try {
        az group create --name $ResourceGroup --location $Location --output none
        Write-Host "✅ Resource group created: $ResourceGroup" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to create resource group: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "2️⃣" "Creating PostgreSQL Server"
    try {
        Write-Host "   This may take 5-10 minutes..." -ForegroundColor $WarningColor
        az postgres server create `
            --resource-group $ResourceGroup `
            --name $DBServerName `
            --location $Location `
            --admin-user pgadmin `
            --admin-password $DBPassword `
            --sku-name B_Gen5_1 `
            --storage-size 51200 `
            --version 11 `
            --backup-retention 7 `
            --geo-redundant-backup Disabled `
            --output none
        Write-Host "✅ PostgreSQL server created: $DBServerName" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to create PostgreSQL server: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "3️⃣" "Creating Database"
    try {
        az postgres db create `
            --resource-group $ResourceGroup `
            --server-name $DBServerName `
            --name modernmobilz `
            --output none
        Write-Host "✅ Database created: modernmobilz" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to create database: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "4️⃣" "Configuring Database Firewall"
    try {
        # Allow Azure services
        az postgres server firewall-rule create `
            --resource-group $ResourceGroup `
            --server-name $DBServerName `
            --name "AllowAzureServices" `
            --start-ip-address "0.0.0.0" `
            --end-ip-address "0.0.0.0" `
            --output none
        
        Write-Host "✅ Firewall rule created for Azure services" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "⚠️  Warning: Firewall configuration may have issues: $_" -ForegroundColor $WarningColor
    }
    
    Show-Step "5️⃣" "Creating App Service Plan"
    try {
        az appservice plan create `
            --name "$AppServiceName-plan" `
            --resource-group $ResourceGroup `
            --location $Location `
            --sku B1 `
            --is-linux `
            --output none
        Write-Host "✅ App Service Plan created" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to create App Service Plan: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "6️⃣" "Creating Web App (Python Backend)"
    try {
        az webapp create `
            --resource-group $ResourceGroup `
            --plan "$AppServiceName-plan" `
            --name $AppServiceName `
            --runtime "python|3.11" `
            --output none
        Write-Host "✅ Web App created: $AppServiceName" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to create Web App: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "7️⃣" "Configuring App Settings"
    try {
        $dbHost = "$DBServerName.postgres.database.azure.com"
        $dbUser = "pgadmin@$DBServerName"
        
        az webapp config appsettings set `
            --resource-group $ResourceGroup `
            --name $AppServiceName `
            --settings `
                DB_HOST=$dbHost `
                DB_NAME="modernmobilz" `
                DB_USER=$dbUser `
                DB_PASSWORD=$DBPassword `
                DB_PORT="5432" `
                FLASK_ENV="production" `
                SCM_DO_BUILD_DURING_DEPLOYMENT="true" `
                PYTHONUNBUFFERED="1" `
            --output none
        
        Write-Host "✅ App settings configured" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to configure app settings: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "8️⃣" "Configuring Startup Command"
    try {
        az webapp config set `
            --resource-group $ResourceGroup `
            --name $AppServiceName `
            --startup-file "gunicorn backend_postgres:app" `
            --output none
        Write-Host "✅ Startup command configured" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "❌ Failed to configure startup: $_" -ForegroundColor $ErrorColor
        exit 1
    }
    
    Show-Step "9️⃣" "Enabling HTTPS Only"
    try {
        az webapp update `
            --resource-group $ResourceGroup `
            --name $AppServiceName `
            --https-only true `
            --output none
        Write-Host "✅ HTTPS enforced" -ForegroundColor $SuccessColor
    } catch {
        Write-Host "⚠️  Warning: Could not enforce HTTPS: $_" -ForegroundColor $WarningColor
    }
    
    # Display deployment summary
    Show-Step "🎉" "Deployment Complete!"
    
    Write-Host ""
    Write-Host "📊 Deployment Summary" -ForegroundColor $InfoColor
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $InfoColor
    Write-Host ""
    Write-Host "🔵 Resource Group:" -ForegroundColor $InfoColor
    Write-Host "   $ResourceGroup" -ForegroundColor $SuccessColor
    Write-Host ""
    Write-Host "🌐 Backend API:" -ForegroundColor $InfoColor
    Write-Host "   https://$AppServiceName.azurewebsites.net" -ForegroundColor $SuccessColor
    Write-Host ""
    Write-Host "💾 Database:" -ForegroundColor $InfoColor
    Write-Host "   Host: $dbHost" -ForegroundColor $SuccessColor
    Write-Host "   User: $dbUser" -ForegroundColor $SuccessColor
    Write-Host "   Database: modernmobilz" -ForegroundColor $SuccessColor
    Write-Host ""
    Write-Host "🔐 Next Steps:" -ForegroundColor $WarningColor
    Write-Host "   1. Push your code to GitHub:"
    Write-Host "      git push origin main" -ForegroundColor $SuccessColor
    Write-Host "   2. Configure GitHub deployment:"
    Write-Host "      az webapp deployment github-actions add \" -ForegroundColor $SuccessColor
    Write-Host "        --resource-group $ResourceGroup \" 
    Write-Host "        --name $AppServiceName \"
    Write-Host "        --repo YOUR_USERNAME/YOUR_REPO \"
    Write-Host "        --branch main \"
    Write-Host "        --runtime python" -ForegroundColor $SuccessColor
    Write-Host "   3. View logs:"
    Write-Host "      az webapp log tail --resource-group $ResourceGroup --name $AppServiceName" -ForegroundColor $SuccessColor
    Write-Host ""
    Write-Host "📚 Full Guide: AZURE_DEPLOYMENT_GUIDE.md" -ForegroundColor $InfoColor
    Write-Host ""
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor $InfoColor
}

# Run deployment
try {
    Deploy-ToAzure
} catch {
    Write-Host "❌ Deployment failed: $_" -ForegroundColor $ErrorColor
    exit 1
}

Write-Host ""
Write-Host "✨ Thank you for using ModernMobilz! Happy deploying! ✨" -ForegroundColor $SuccessColor
Write-Host ""
