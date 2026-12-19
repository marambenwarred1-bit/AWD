# Monitoring (Actuator + Prometheus + Grafana)

Every Java service exposes `/actuator/health` and `/actuator/prometheus`.

    docker compose up -d      # from this folder; Docker must be running

- Prometheus: http://localhost:9090 (Status > Targets: all 7 should be UP)
- Grafana: http://localhost:3000 (admin / admin), dashboard "Forest Fire - Services"

Prometheus scrapes the services on the host at `host.docker.internal:<port>`, so start the services first.

## Without Docker (Windows)

Prometheus and Grafana run as portable zips, no admin rights needed.

1. Download and extract (each into its own folder under `%USERPROFILE%\tools\`):
   - `prometheus-2.53.0.windows-amd64.zip` (github.com/prometheus/prometheus/releases) into `tools\prometheus\`
   - `grafana-11.1.0.windows-amd64.zip` (dl.grafana.com/oss/release/) into `tools\grafana\`
2. Start the Java services, then from PowerShell:

        powershell -ExecutionPolicy Bypass -File local\start-local.ps1

3. Prometheus http://localhost:9090, Grafana http://localhost:3000 (admin / admin), dashboard "Forest Fire - Services".
4. Stop both: `powershell -ExecutionPolicy Bypass -File local\stop-local.ps1`

`local/` has the same configuration as the Docker setup, with `localhost` instead of `host.docker.internal`. Data is stored in `%USERPROFILE%\tools\monitoring-data`.
