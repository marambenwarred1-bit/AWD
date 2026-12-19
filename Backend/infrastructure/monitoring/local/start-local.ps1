# Runs Prometheus + Grafana on Windows without Docker.
# Tools are expected in $env:USERPROFILE\tools\{prometheus,grafana} (portable zips, see ../README.md).
$ErrorActionPreference = "Stop"
$here  = $PSScriptRoot
$tools = Join-Path $env:USERPROFILE "tools"
$prom  = (Get-ChildItem (Join-Path $tools "prometheus") -Directory | Select-Object -First 1).FullName
$graf  = (Get-ChildItem (Join-Path $tools "grafana") -Directory | Select-Object -First 1).FullName
$data  = Join-Path $tools "monitoring-data"
New-Item -ItemType Directory -Force "$data\prometheus", "$data\grafana" | Out-Null

Start-Process -FilePath "$prom\prometheus.exe" -WorkingDirectory $prom -WindowStyle Hidden `
  -ArgumentList "--config.file=`"$here\prometheus.yml`"", "--storage.tsdb.path=`"$data\prometheus`""

$env:FF_DASHBOARDS_DIR          = (Resolve-Path "$here\..\grafana\dashboards").Path
$env:GF_PATHS_PROVISIONING      = "$here\provisioning"
$env:GF_PATHS_DATA              = "$data\grafana"
$env:GF_SECURITY_ADMIN_USER     = "admin"
$env:GF_SECURITY_ADMIN_PASSWORD = "admin"
Start-Process -FilePath "$graf\bin\grafana-server.exe" -WorkingDirectory $graf -WindowStyle Hidden `
  -ArgumentList "--homepath=`"$graf`""

Write-Host "Prometheus: http://localhost:9090   Grafana: http://localhost:3000 (admin / admin)"
