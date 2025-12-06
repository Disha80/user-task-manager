# API Testing Script for User Management System
# This script tests all API endpoints

$baseUrl = "http://127.0.0.1:5000/api"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Testing User Management API" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Test 1: Health Check
Write-Host "[1] Testing Health Check..." -ForegroundColor Yellow
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/health" -Method Get
    Write-Host "✓ Health Check: " -ForegroundColor Green -NoNewline
    Write-Host ($health | ConvertTo-Json)
} catch {
    Write-Host "✗ Health Check Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 2: Register User
Write-Host "[2] Testing User Registration..." -ForegroundColor Yellow
$registerBody = @{
    name = "John Doe"
    email = "john.doe@example.com"
    password = "securePass123"
} | ConvertTo-Json

try {
    $register = Invoke-RestMethod -Uri "$baseUrl/register" -Method Post -Body $registerBody -ContentType "application/json"
    Write-Host "✓ User Registered: " -ForegroundColor Green -NoNewline
    Write-Host ($register | ConvertTo-Json)
} catch {
    Write-Host "✗ Registration Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 3: Login User
Write-Host "[3] Testing User Login..." -ForegroundColor Yellow
$loginBody = @{
    email = "john.doe@example.com"
    password = "securePass123"
} | ConvertTo-Json

try {
    $login = Invoke-RestMethod -Uri "$baseUrl/login" -Method Post -Body $loginBody -ContentType "application/json"
    $token = $login.token
    Write-Host "✓ Login Successful! Token received." -ForegroundColor Green
    Write-Host "Token: $token" -ForegroundColor Cyan
} catch {
    Write-Host "✗ Login Failed: $_" -ForegroundColor Red
    exit
}
Write-Host ""

# Test 4: Get User Details
Write-Host "[4] Testing Get User Details..." -ForegroundColor Yellow
$headers = @{
    Authorization = "Bearer $token"
}
try {
    $userDetails = Invoke-RestMethod -Uri "$baseUrl/user" -Method Get -Headers $headers
    Write-Host "✓ User Details Retrieved: " -ForegroundColor Green -NoNewline
    Write-Host ($userDetails | ConvertTo-Json)
} catch {
    Write-Host "✗ Get User Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 5: Update User
Write-Host "[5] Testing Update User..." -ForegroundColor Yellow
$updateBody = @{
    name = "John Doe Updated"
    email = "john.updated@example.com"
} | ConvertTo-Json

try {
    $updated = Invoke-RestMethod -Uri "$baseUrl/user" -Method Put -Body $updateBody -ContentType "application/json" -Headers $headers
    Write-Host "✓ User Updated: " -ForegroundColor Green -NoNewline
    Write-Host ($updated | ConvertTo-Json)
} catch {
    Write-Host "✗ Update Failed: $_" -ForegroundColor Red
}
Write-Host ""

# Test 6: Delete User
Write-Host "[6] Testing Delete User..." -ForegroundColor Yellow
try {
    $deleted = Invoke-RestMethod -Uri "$baseUrl/user" -Method Delete -Headers $headers
    Write-Host "✓ User Deleted: " -ForegroundColor Green -NoNewline
    Write-Host ($deleted | ConvertTo-Json)
} catch {
    Write-Host "✗ Delete Failed: $_" -ForegroundColor Red
}
Write-Host ""

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "All Tests Completed!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
