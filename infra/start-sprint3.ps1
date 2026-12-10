[CmdletBinding()]
param(
    [ValidatePattern('^geoservice-s3-[a-z0-9][a-z0-9-]*$')]
    [string]$Instance = 'geoservice-s3-day2',
    [ValidateRange(1, 65535)][int]$FrontendPort = 15174,
    [ValidateRange(1, 65535)][int]$ApiPort = 18181
)
$ErrorActionPreference = 'Stop'
if ($FrontendPort -eq $ApiPort) { throw 'FrontendPort and ApiPort must be different.' }

$previousFrontendPort = $env:S3_FRONTEND_PORT
$previousApiPort = $env:S3_API_PORT
Push-Location $PSScriptRoot
try {
    $env:S3_FRONTEND_PORT = $FrontendPort
    $env:S3_API_PORT = $ApiPort
    $demoComposeArgs = @('compose', '-p', $Instance, '--env-file', 'demo.env', '-f', 'docker-compose.yml',
                 '-f', 'docker-compose.demo.yml', '-f', 'docker-compose.sprint3.yml', '--profile', 'dev')
    & docker @demoComposeArgs config --quiet
    if ($LASTEXITCODE) { throw 'Compose configuration is invalid.' }
    & docker @demoComposeArgs up --build --detach --wait --wait-timeout 240
    if ($LASTEXITCODE) { throw 'Startup failed. For a port conflict, choose -FrontendPort and -ApiPort.' }
    & docker @demoComposeArgs exec -T utility_service python -m seeds.runners.inspect_office_preview
    if ($LASTEXITCODE) { throw 'This dataset is not fresh. Use a new -Instance, -FrontendPort and -ApiPort.' }
    Write-Output "$Instance  http://127.0.0.1:$FrontendPort"
} finally {
    $env:S3_FRONTEND_PORT = $previousFrontendPort
    $env:S3_API_PORT = $previousApiPort
    Pop-Location
}
