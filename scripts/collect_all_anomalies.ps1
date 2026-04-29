cd d:\dcml-windows-anomaly-detector

Write-Host "Starting automated anomaly collection (approx 15 minutes total)..."

Write-Host "--- Starting CPU Anomaly (5 minutes) ---"
$cpuInjector = Start-Process -FilePath "python" -ArgumentList "-m src.injectors.inject_cpu --duration 300" -PassThru
Start-Process -FilePath "python" -ArgumentList "-m src.collect_data --label 1 --scenario cpu_anomaly --duration 300 --output data/raw/cpu_anomaly.csv" -Wait

Write-Host "--- Starting Memory Anomaly (5 minutes) ---"
$memInjector = Start-Process -FilePath "python" -ArgumentList "-m src.injectors.inject_memory --duration 300 --max-mb 1024" -PassThru
Start-Process -FilePath "python" -ArgumentList "-m src.collect_data --label 1 --scenario memory_anomaly --duration 300 --output data/raw/memory_anomaly.csv" -Wait

Write-Host "--- Starting Disk Anomaly (5 minutes) ---"
$diskInjector = Start-Process -FilePath "python" -ArgumentList "-m src.injectors.inject_disk --duration 300 --file-size-mb 256" -PassThru
Start-Process -FilePath "python" -ArgumentList "-m src.collect_data --label 1 --scenario disk_anomaly --duration 300 --output data/raw/disk_anomaly.csv" -Wait

Write-Host "--- All anomalies collected successfully! ---"
