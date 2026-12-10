# Docker, authentication and API usage

Moved from the README so the front page stays focused. The container workflow is the supported way to run the HTTP API.

## Docker Compose

The supported Compose workflow uses Doppler project `repopilot`, config `dev`, to inject the required `REP_PILOT_API_TOKEN` at runtime. Never commit or print the token.

```bash
doppler configure get project config
doppler run -- docker compose up --build -d
doppler run -- docker compose ps
doppler run -- docker compose logs --no-color --tail=50 repopilot
```

- API documentation: [http://127.0.0.1:8010/docs](http://127.0.0.1:8010/docs)
- Liveness: [http://127.0.0.1:8010/health/live](http://127.0.0.1:8010/health/live)
- Readiness: [http://127.0.0.1:8010/health/ready](http://127.0.0.1:8010/health/ready)

Compose publishes container port `8000` to host loopback port `8010`. The configured service runs as non-root, drops Linux capabilities, enables `no-new-privileges`, uses a read-only root filesystem with `/tmp` as tmpfs, and stores persistent data in the `repopilot_data` named volume.

The default Compose file does not mount arbitrary host source directories into the container. A path submitted to the Docker API must already be visible inside the container (for example `/app`); use the local Python API when indexing a Windows or macOS host path, or add an explicitly reviewed read-only bind mount for a controlled deployment.

If port 8010 is occupied, change the host side only (for example `127.0.0.1:8011:8000`) and update the dashboard proxy/URLs together. Avoid stopping unrelated containers or deleting the named volume.

## Authentication

Every `/api/*` route requires:

```http
Authorization: Bearer <REP_PILOT_API_TOKEN>
```

Missing or invalid credentials return `401`. `/health/live` and `/health/ready` are public for monitoring. This is a single shared local token, **not** a multi-user identity or role system.

Example request without printing the token:

**macOS/Linux**

```bash
API_TOKEN="$(doppler secrets get REP_PILOT_API_TOKEN --plain)"
curl -H "Authorization: Bearer $API_TOKEN" http://127.0.0.1:8010/api/repos
unset API_TOKEN
```

**Windows PowerShell**

```powershell
$apiToken = doppler secrets get REP_PILOT_API_TOKEN --plain
Invoke-RestMethod -Uri http://127.0.0.1:8010/api/repos -Headers @{ Authorization = "Bearer $apiToken" }
Remove-Variable apiToken
```

Avoid shell tracing or commands that echo environment values. Compose validation without Doppler is expected to fail safely when the required token interpolation is missing.

## API example

The following uses the Docker API base URL and the Doppler-managed token. The request body is illustrative; replace the path with a repository accessible to the process.

```bash
API_TOKEN="$(doppler secrets get REP_PILOT_API_TOKEN --plain)"

curl -H "Authorization: Bearer $API_TOKEN" \
  http://127.0.0.1:8010/api/repos

curl -X POST http://127.0.0.1:8010/api/repos \
  -H "Authorization: Bearer $API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"path":"/absolute/path/to/project"}'

unset API_TOKEN
```

See [docs/api.md](docs/api.md) or the interactive [OpenAPI docs](http://127.0.0.1:8010/docs) for the full route reference.
