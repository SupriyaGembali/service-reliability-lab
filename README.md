# Service Reliability Lab

A tiny FastAPI service used to demonstrate container basics, health reporting, automated tests, and a clear recovery procedure. It runs locally with Docker Desktop and does not require a cloud account or paid service.

## Prerequisites

- Windows 10 or 11 with Docker Desktop installed and running in Linux-container mode.
- Python 3.10 or newer only if you want to run the tests directly on Windows.

## Start

From this directory, run:

```powershell
docker compose up --build -d
```

Compose builds the image and starts the service in the background. The service listens on port 8000 inside the container and is published on the host loopback address at `http://localhost:8000`; other machines on the network cannot connect through this port mapping.

## Endpoints and health verification

- `GET /` serves a small responsive landing page for the service.
- `GET /health` returns `{"status":"ok"}` when the process can handle an HTTP request.

Check the endpoints in PowerShell:

```powershell
Invoke-RestMethod http://localhost:8000/
Invoke-RestMethod http://localhost:8000/health
docker compose ps
```

Wait for `service` to show `Up ... (healthy)` in `docker compose ps`. Docker runs the healthcheck every 30 seconds; the initial status can briefly be `starting`.

The healthcheck asks the app's `/health` route over loopback from inside the container. It checks that the HTTP server responds, not downstream dependencies or end-to-end behavior.

## Tests

Run the tests on Windows with a local virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
```

The test dependencies are separate from the runtime image.

## Local verification

Verified on Windows with Docker Desktop:

- Pytest: **2 passed**.
- Docker Compose configuration: valid (`docker compose config -q`).
- `GET /` and `GET /health`: HTTP 200.
- Container: `healthy`, running as UID `10001`, with a read-only root filesystem.
- Process-exit recovery: verified by signaling Uvicorn with `SIGTERM`; Docker restarted the process, health returned to `healthy`, and `/health` returned `ok`.

## Logs and recovery

```powershell
docker compose logs --follow service
```

Compose sets `restart: unless-stopped`. Docker restarts the container if its main process exits, and normally starts it again when the Docker daemon restarts unless the container was manually stopped. Docker uses restart backoff and start conditions, so this is not an instant or unlimited recovery guarantee. It does not fix a crash loop or recover a hung process. A healthcheck failure marks the container unhealthy; Docker Compose does not restart it solely because it is unhealthy. See [RUNBOOK.md](RUNBOOK.md) for investigation and recovery steps.

Uvicorn writes its standard access and error logs to the container output, which `docker compose logs` reads.

To demonstrate recovery after the service has been running for at least 10 seconds, signal its main process from inside the container so Uvicorn exits:

```powershell
Start-Sleep -Seconds 12
docker compose exec service python -c "import os, signal; os.kill(1, signal.SIGTERM)"
Start-Sleep -Seconds 6
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

Docker performs the restart asynchronously; wait for `service` to return to `Up`/`healthy` and `/health` to return `ok`. A direct `docker compose kill` or `stop` is an intentional stop and suppresses the restart policy, so it is not a valid way to demonstrate automatic process-exit recovery. This demonstrates recovery from process exit, not recovery from every unhealthy condition.

## Shutdown

```powershell
docker compose down
```

## Design decisions

- Two routes keep the application small while demonstrating a liveness-style health response and a normal service response; FastAPI's documentation and schema routes are disabled to keep the exposed surface intentional.
- A slim official Python image, only two runtime packages, a non-root UID, a read-only root filesystem, dropped Linux capabilities, and `no-new-privileges` reduce image contents and runtime privileges.
- The published port binds to host loopback for local-only access; the app still listens on `0.0.0.0` inside the container so Docker can route traffic to it.
- Compose provides one-command startup, a local HTTP healthcheck, and process-exit recovery without adding an external service.

## One production improvement

I would add an external availability monitor and alert routing. A container health status is local diagnostic information; by itself it does not notify an on-call engineer or establish whether users can reach the service.
