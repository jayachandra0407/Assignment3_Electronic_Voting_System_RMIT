Write-Host "🧪 Testing System After Database Fix" -ForegroundColor Green

Write-Host "`n1. Checking database tables..." -ForegroundColor Yellow
docker exec voting-system-db-1 mysql -u votinguser -pvotingpass votingdb -e "SHOW TABLES;" 2>&1

Write-Host "`n2. Testing Basic Endpoints:" -ForegroundColor Yellow

Write-Host "   - Root endpoint..." -ForegroundColor Cyan
curl.exe -k "https://localhost:8443/" 2>&1

Write-Host "`n   - Password requirements..." -ForegroundColor Cyan
curl.exe -k "https://localhost:8443/auth/password-requirements" 2>&1

Write-Host "`n3. Testing Registration:" -ForegroundColor Yellow

# Test voter registration
Write-Host "   - Registering voter..." -ForegroundColor Cyan
$voterBody = @{
    name = "Test Voter"
    email = "voter@test.com"
    password = "SecurePass123!"
    role = "voter"
} | ConvertTo-Json -Compress
curl.exe -k -X POST "https://localhost:8443/auth/register" -H "Content-Type: application/json" -d $voterBody 2>&1

Write-Host "`n   - Registering candidate..." -ForegroundColor Cyan
$candidateBody = @{
    name = "Test Candidate"
    email = "candidate@test.com"
    password = "SecurePass123!"
    role = "candidate"
    symbol = "star"
} | ConvertTo-Json -Compress
curl.exe -k -X POST "https://localhost:8443/auth/register" -H "Content-Type: application/json" -d $candidateBody 2>&1

Write-Host "`n4. Testing Other Endpoints:" -ForegroundColor Yellow

Write-Host "   - Election results..." -ForegroundColor Cyan
curl.exe -k "https://localhost:8443/results" 2>&1

Write-Host "`n   - Admin stats..." -ForegroundColor Cyan
curl.exe -k "https://localhost:8443/admin/stats" 2>&1

Write-Host "`n   - Audit logs..." -ForegroundColor Cyan
curl.exe -k "https://localhost:8443/admin/audit-logs?limit=3" 2>&1

Write-Host "`n🎯 System Testing Complete!" -ForegroundColor Green
Write-Host "   Open https://localhost:8443/docs in browser for interactive testing" -ForegroundColor Cyan