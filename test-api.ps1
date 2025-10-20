Write-Host "Testing Electronic Voting System API..." -ForegroundColor Green

# Function to make HTTPS requests ignoring certificate errors
function Invoke-HTTPSRequest {
    param([string]$Uri, [string]$Method = "GET", [string]$Body = $null)
    
    try {
        # Create HTTP client that ignores certificate errors
        Add-Type -TypeDefinition @"
            using System;
            using System.Net;
            using System.Net.Security;
            using System.Security.Cryptography.X509Certificates;
            public class CertificateValidator {
                public static bool Validate(object sender, X509Certificate certificate, X509Chain chain, SslPolicyErrors sslPolicyErrors) {
                    return true;
                }
            }
"@
        
        [System.Net.ServicePointManager]::ServerCertificateValidationCallback = [CertificateValidator]::Validate
        
        # Create web client
        $webClient = New-Object System.Net.WebClient
        $webClient.Headers.Add("Content-Type", "application/json")
        
        if ($Method -eq "POST" -and $Body) {
            $response = $webClient.UploadString($Uri, $Method, $Body)
        } else {
            $response = $webClient.DownloadString($Uri)
        }
        
        return $response
    }
    catch {
        return "Error: $($_.Exception.Message)"
    }
}

# Test 1: Health Check
Write-Host "`nTesting Health Check..." -ForegroundColor Yellow
$health = Invoke-HTTPSRequest -Uri "https://localhost:8443/health"
Write-Host "Health Check: $health" -ForegroundColor Green

# Test 2: Get Candidates
Write-Host "`nTesting Candidates Endpoint..." -ForegroundColor Yellow
$candidates = Invoke-HTTPSRequest -Uri "https://localhost:8443/candidates"
Write-Host "Candidates: $candidates" -ForegroundColor Green

# Test 3: Get Results
Write-Host "`nTesting Results Endpoint..." -ForegroundColor Yellow
$results = Invoke-HTTPSRequest -Uri "https://localhost:8443/results"
Write-Host "Results: $results" -ForegroundColor Green

Write-Host "`nTesting Complete!" -ForegroundColor Green