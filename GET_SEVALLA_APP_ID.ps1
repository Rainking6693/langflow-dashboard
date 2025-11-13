# Get Sevalla Application ID
$ErrorActionPreference = "Continue"

$SEVALLA_API_KEY = "8e3ba0103501704e7350cf9c7cc34b863b3f363bd1568f5390de16fa7ba98dbc"
$API_URL = "https://api.sevalla.com/v2"

$headers = @{
    "Authorization" = "Bearer $SEVALLA_API_KEY"
    "Accept" = "application/json"
    "Content-Type" = "application/json"
}

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "Fetching Sevalla Application IDs" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

try {
    # Get applications
    Write-Host "Fetching applications from Sevalla API..." -ForegroundColor Yellow
    Write-Host ""

    $response = Invoke-RestMethod -Uri "$API_URL/applications" -Headers $headers -Method Get

    if ($response.data) {
        Write-Host "Found $($response.data.Count) application(s):" -ForegroundColor Green
        Write-Host ""

        foreach ($app in $response.data) {
            Write-Host "================================================" -ForegroundColor Cyan
            Write-Host "Application Name: $($app.attributes.name)" -ForegroundColor White
            Write-Host "Application ID: $($app.id)" -ForegroundColor Yellow
            Write-Host "Status: $($app.attributes.status)" -ForegroundColor $(
                switch ($app.attributes.status) {
                    "running" { "Green" }
                    "deploying" { "Yellow" }
                    "stopped" { "Red" }
                    default { "Gray" }
                }
            )

            if ($app.attributes.url) {
                Write-Host "URL: https://$($app.attributes.url)" -ForegroundColor Cyan
            }

            Write-Host ""
            Write-Host "GitHub Secret Configuration:" -ForegroundColor Magenta
            Write-Host "-----------------------------------" -ForegroundColor Gray
            Write-Host "Name:  SEVALLA_APP_ID" -ForegroundColor White
            Write-Host "Value: $($app.id)" -ForegroundColor Yellow
            Write-Host "-----------------------------------" -ForegroundColor Gray
            Write-Host ""
        }

        Write-Host "============================================" -ForegroundColor Cyan
        Write-Host "Next Steps:" -ForegroundColor Cyan
        Write-Host "============================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "1. Copy the Application ID above" -ForegroundColor White
        Write-Host "2. Go to: https://github.com/RAINKING6693/langflow-dashboard/settings/secrets/actions" -ForegroundColor White
        Write-Host "3. Click 'New repository secret'" -ForegroundColor White
        Write-Host "4. Name: SEVALLA_APP_ID" -ForegroundColor Yellow
        Write-Host "5. Value: [paste the ID]" -ForegroundColor Yellow
        Write-Host "6. Click 'Add secret'" -ForegroundColor White
        Write-Host ""
        Write-Host "Also add this secret:" -ForegroundColor White
        Write-Host "-----------------------------------" -ForegroundColor Gray
        Write-Host "Name:  SEVALLA_API_KEY" -ForegroundColor Yellow
        Write-Host "Value: $SEVALLA_API_KEY" -ForegroundColor Yellow
        Write-Host "-----------------------------------" -ForegroundColor Gray
        Write-Host ""

    } else {
        Write-Host "No applications found." -ForegroundColor Yellow
    }

} catch {
    Write-Host "Error connecting to Sevalla API:" -ForegroundColor Red
    Write-Host "  $($_.Exception.Message)" -ForegroundColor Red

    if ($_.ErrorDetails) {
        Write-Host "  Details: $($_.ErrorDetails.Message)" -ForegroundColor Red
    }

    Write-Host ""
    Write-Host "Possible solutions:" -ForegroundColor Yellow
    Write-Host "  - Check if API key is still valid" -ForegroundColor Yellow
    Write-Host "  - Verify network connectivity" -ForegroundColor Yellow
    Write-Host "  - Check Sevalla API documentation for changes" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Cyan
Write-Host ""
