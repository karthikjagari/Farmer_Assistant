# Script to push Farmer Assistance Platform to GitHub
# Make sure you have created a GitHub repository first!

Write-Host "Farmer Assistance Platform - GitHub Push Script" -ForegroundColor Cyan
Write-Host "=" * 50 -ForegroundColor Cyan
Write-Host ""

# Check if remote already exists
$remoteExists = git remote -v 2>$null

if ($remoteExists) {
    Write-Host "Current remote repositories:" -ForegroundColor Yellow
    git remote -v
    Write-Host ""
    $useExisting = Read-Host "Use existing remote? (y/n)"
    
    if ($useExisting -eq 'n' -or $useExisting -eq 'N') {
        $remoteName = Read-Host "Enter remote name (default: origin)"
        if ([string]::IsNullOrWhiteSpace($remoteName)) { $remoteName = "origin" }
        git remote remove $remoteName 2>$null
    }
}

if (-not $remoteExists -or $useExisting -eq 'n' -or $useExisting -eq 'N') {
    Write-Host ""
    Write-Host "Please provide your GitHub repository URL:" -ForegroundColor Yellow
    Write-Host "Examples:" -ForegroundColor White
    Write-Host "  - https://github.com/username/farmer-assistance-platform.git" -ForegroundColor Gray
    Write-Host "  - git@github.com:username/farmer-assistance-platform.git" -ForegroundColor Gray
    Write-Host ""
    
    $repoUrl = Read-Host "GitHub Repository URL"
    
    if ([string]::IsNullOrWhiteSpace($repoUrl)) {
        Write-Host "ERROR: Repository URL is required!" -ForegroundColor Red
        exit 1
    }
    
    $remoteName = Read-Host "Remote name (default: origin)"
    if ([string]::IsNullOrWhiteSpace($remoteName)) { $remoteName = "origin" }
    
    Write-Host ""
    Write-Host "Adding remote repository..." -ForegroundColor Yellow
    git remote add $remoteName $repoUrl
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "SUCCESS: Remote added!" -ForegroundColor Green
    } else {
        Write-Host "ERROR: Failed to add remote" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow

# Check current branch
$branch = git branch --show-current
if ([string]::IsNullOrWhiteSpace($branch)) {
    $branch = "main"
}

Write-Host "Branch: $branch" -ForegroundColor Cyan

# Push to GitHub
git push -u $remoteName $branch

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "SUCCESS: Code pushed to GitHub!" -ForegroundColor Green
    Write-Host "Your repository is now available on GitHub!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "ERROR: Failed to push to GitHub" -ForegroundColor Red
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  1. Repository doesn't exist on GitHub - create it first" -ForegroundColor White
    Write-Host "  2. Authentication required - you may need to set up GitHub credentials" -ForegroundColor White
    Write-Host "  3. Network issues - check your internet connection" -ForegroundColor White
}

