# Vyamit Backend - New Google Cloud Account Setup Helper
# This script helps you configure the new Google Cloud credentials

Write-Host "🚀 Vyamit - New Google Cloud Setup Helper" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check if service account JSON exists
Write-Host "📋 Step 1: Checking for service account JSON..." -ForegroundColor Yellow

$serviceAccountFile = "vyamit-service-account.json"

if (Test-Path $serviceAccountFile) {
    Write-Host "✅ Service account file found: $serviceAccountFile" -ForegroundColor Green
} else {
    Write-Host "❌ Service account file NOT found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please download your service account JSON from:" -ForegroundColor Yellow
    Write-Host "https://console.cloud.google.com/iam-admin/serviceaccounts" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Then save it as: $serviceAccountFile" -ForegroundColor Yellow
    Write-Host "In this directory: $(Get-Location)" -ForegroundColor Yellow
    Write-Host ""
    
    $continue = Read-Host "Do you want to continue anyway? (Y/N)"
    if ($continue -ne "Y" -and $continue -ne "y") {
        exit 1
    }
}

# Step 2: Check .env file
Write-Host ""
Write-Host "📋 Step 2: Checking .env configuration..." -ForegroundColor Yellow

if (Test-Path ".env") {
    $envContent = Get-Content ".env" -Raw
    
    # Check for new project ID
    if ($envContent -match "GOOGLE_CLOUD_PROJECT=vyamit-production") {
        Write-Host "✅ Project ID configured correctly" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Project ID needs to be updated in .env" -ForegroundColor Yellow
        Write-Host "   Current: $(($envContent -split "`n" | Select-String 'GOOGLE_CLOUD_PROJECT').ToString().Trim())" -ForegroundColor Gray
        Write-Host "   Update to: GOOGLE_CLOUD_PROJECT=your-project-id" -ForegroundColor Yellow
    }
    
    # Check for service account file reference
    if ($envContent -match "GOOGLE_APPLICATION_CREDENTIALS=$serviceAccountFile") {
        Write-Host "✅ Service account file configured correctly" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Service account file reference needs update" -ForegroundColor Yellow
    }
} else {
    Write-Host "❌ .env file not found!" -ForegroundColor Red
    exit 1
}

# Step 3: Prompt for project ID
Write-Host ""
Write-Host "📋 Step 3: Project Configuration" -ForegroundColor Yellow
Write-Host ""
Write-Host "Enter your NEW Google Cloud Project ID:" -ForegroundColor Cyan
Write-Host "(Example: vyamit-production or vyamit-production-123456)" -ForegroundColor Gray
$projectId = Read-Host "Project ID"

if ([string]::IsNullOrWhiteSpace($projectId)) {
    Write-Host "❌ Project ID cannot be empty!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "You entered: $projectId" -ForegroundColor Cyan
$confirm = Read-Host "Is this correct? (Y/N)"

if ($confirm -ne "Y" -and $confirm -ne "y") {
    Write-Host "❌ Setup cancelled" -ForegroundColor Red
    exit 0
}

# Step 4: Update .env file
Write-Host ""
Write-Host "📋 Step 4: Updating .env file..." -ForegroundColor Yellow

$envPath = ".\.env"
$envContent = Get-Content $envPath -Raw

# Update project ID
$envContent = $envContent -replace "GOOGLE_CLOUD_PROJECT=.*", "GOOGLE_CLOUD_PROJECT=$projectId"

# Ensure service account file is set
if ($envContent -notmatch "GOOGLE_APPLICATION_CREDENTIALS=$serviceAccountFile") {
    $envContent = $envContent -replace "GOOGLE_APPLICATION_CREDENTIALS=.*", "GOOGLE_APPLICATION_CREDENTIALS=$serviceAccountFile"
}

# Save updated .env
Set-Content -Path $envPath -Value $envContent

Write-Host "✅ .env file updated successfully!" -ForegroundColor Green

# Step 5: Test configuration
Write-Host ""
Write-Host "📋 Step 5: Testing configuration..." -ForegroundColor Yellow

# Activate virtual environment
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Gray
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host "⚠️  Virtual environment not found, skipping activation" -ForegroundColor Yellow
}

# Test if service account file is valid JSON
if (Test-Path $serviceAccountFile) {
    try {
        $jsonContent = Get-Content $serviceAccountFile -Raw | ConvertFrom-Json
        
        if ($jsonContent.project_id) {
            Write-Host "✅ Service account JSON is valid" -ForegroundColor Green
            Write-Host "   Project in JSON: $($jsonContent.project_id)" -ForegroundColor Gray
            
            if ($jsonContent.project_id -ne $projectId) {
                Write-Host "⚠️  WARNING: Project ID mismatch!" -ForegroundColor Red
                Write-Host "   .env has: $projectId" -ForegroundColor Yellow
                Write-Host "   JSON has: $($jsonContent.project_id)" -ForegroundColor Yellow
                Write-Host "   These should match!" -ForegroundColor Red
            }
        }
    } catch {
        Write-Host "❌ Service account JSON is invalid or corrupted" -ForegroundColor Red
    }
}

# Test Python import
Write-Host ""
Write-Host "Testing Python configuration..." -ForegroundColor Gray

$testResult = python -c @"
try:
    from app.config.settings import get_settings
    s = get_settings()
    print(f'Project ID: {s.google_cloud_project}')
    print(f'Credentials file: {s.google_application_credentials}')
    print('✅ Configuration loaded successfully!')
except Exception as e:
    print(f'❌ Error: {e}')
"@

Write-Host $testResult

# Step 6: Final summary
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "📊 Setup Summary" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Project ID: $projectId" -ForegroundColor White
Write-Host "Service Account File: $serviceAccountFile" -ForegroundColor White
Write-Host "Configuration File: .env" -ForegroundColor White
Write-Host ""

# Step 7: Next steps
Write-Host "🎯 Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Verify APIs are enabled in Google Cloud Console:" -ForegroundColor White
Write-Host "   https://console.cloud.google.com/apis/dashboard?project=$projectId" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Required APIs:" -ForegroundColor White
Write-Host "   ✓ Vertex AI API" -ForegroundColor Gray
Write-Host "   ✓ Cloud Text-to-Speech API" -ForegroundColor Gray
Write-Host "   ✓ Cloud Speech-to-Text API" -ForegroundColor Gray
Write-Host "   ✓ Generative Language API" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start the backend:" -ForegroundColor White
Write-Host "   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload" -ForegroundColor Cyan
Write-Host ""
Write-Host "4. Test the API:" -ForegroundColor White
Write-Host "   curl http://localhost:8000/health/live" -ForegroundColor Cyan
Write-Host ""
Write-Host "📚 For detailed instructions, see:" -ForegroundColor Yellow
Write-Host "   NEW_GOOGLE_CLOUD_SETUP.md" -ForegroundColor Cyan
Write-Host ""
Write-Host "✅ Setup helper completed!" -ForegroundColor Green
Write-Host ""
