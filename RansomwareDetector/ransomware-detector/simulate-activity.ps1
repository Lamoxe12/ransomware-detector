$detectUri = "http://127.0.0.1:8000/detect"
$statusUri = "http://127.0.0.1:8000/status"

Write-Host "[*] Payload simulation running"
Write-Host "[*] Press CTRL+C to stop manually"

while ($true) {

    # Check system control state
    $status = Invoke-RestMethod -Uri $statusUri -Method GET

    if ($status.isolated -eq $true) {
        Write-Host "[!] Host isolated by SOC – stopping activity"
        break
    }

    if ($status.terminated -eq $true) {
        Write-Host "[X] Process terminated by SOC"
        exit
    }

    # Decide behavior mode
    $mode = Get-Random -Minimum 1 -Maximum 100

    if ($mode -le 70) {
        # Benign
        $fileMods = Get-Random -Minimum 1 -Maximum 5
        $uniqueFiles = Get-Random -Minimum 1 -Maximum 5
        $label = "BENIGN"
        $behaviorType = "Normal"
        $groundTruth = 0
    }
    elseif ($mode -le 85) {
        # Crypto-like
        $fileMods = Get-Random -Minimum 30 -Maximum 50
        $uniqueFiles = Get-Random -Minimum 25 -Maximum 45
        $label = "CRYPTO-LIKE"
        $behaviorType = "Crypto-like"
        $groundTruth = 1
    }
    elseif ($mode -le 95) {
        # Locky-like
        $fileMods = Get-Random -Minimum 20 -Maximum 35
        $uniqueFiles = Get-Random -Minimum 15 -Maximum 30
        $label = "LOCKY-LIKE"
        $behaviorType = "Locky-like"
        $groundTruth = 1
    }
    else {
        # WannaCry-like
        $fileMods = Get-Random -Minimum 40 -Maximum 60
        $uniqueFiles = Get-Random -Minimum 35 -Maximum 55
        $label = "WANNACRY-LIKE"
        $behaviorType = "WannaCry-like"
        $groundTruth = 1
    }

    $timestamp = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()

    # Build JSON payload
    $json = @{
        file_modifications = $fileMods
        unique_files       = $uniqueFiles
        behavior_type      = $behaviorType
        ground_truth       = $groundTruth
        timestamp          = $timestamp
    } | ConvertTo-Json -Compress

    Write-Host "[" + $label + "] mods=" + $fileMods + " files=" + $uniqueFiles

    # Send to detection API
    Invoke-RestMethod -Uri $detectUri -Method POST -Body $json | Out-Null

    Start-Sleep -Seconds 3
}
