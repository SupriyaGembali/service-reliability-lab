# Runbook: Service health check failing

## Alert

**Signal:** An operator or external monitor observes that the Compose service is `unhealthy`, or `/health` does not return HTTP 200. Docker Compose does not send an alert itself; this runbook describes the response when the condition is noticed.

## Symptoms

- `docker compose ps` reports `unhealthy`, `restarting`, or `exited`.
- Requests to `http://localhost:8000/health` fail or time out.
- Recent application errors appear in the container logs.

## Investigate

1. Check container state and health details:

   ```powershell
   docker compose ps
   docker inspect --format='{{json .State.Health}}' (docker compose ps -q service)
   ```

2. Read recent logs:

   ```powershell
   docker compose logs --tail 100 service
   ```

3. Check whether the endpoint responds from Windows:

   ```powershell
   Invoke-RestMethod http://localhost:8000/health
   ```

4. If the container is running, compare the healthcheck output in `docker inspect` with the application logs. If it is restarting or exited, inspect the exit state and logs for startup errors. Confirm Docker Desktop is running and port 8000 is not claimed by another local service.

## Recover

- If the process exited, allow the Compose restart policy a short time to restart it, then check `docker compose ps` and the endpoint again.
- If it remains unhealthy while running, preserve the logs, then try one controlled restart:

  ```powershell
  docker compose restart service
  docker compose ps
  Invoke-RestMethod http://localhost:8000/health
  ```

- If a new image or configuration change caused the issue, restore the last known working change and rebuild with `docker compose up --build -d`.
- If it continues to fail, avoid repeated restarts; capture the logs, health output, and recent changes for escalation.

## Escalate

Escalate to the service owner if the service remains unhealthy after one controlled restart, repeatedly enters a crash loop, or the cause appears to be a host or Docker Desktop issue. Include timestamps, `docker compose ps`, healthcheck output, the last 100 log lines, and the changes immediately preceding the failure.
