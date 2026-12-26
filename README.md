# Gordon live API

This bundle serves the portfolio page and reports **real measurements from the running Gordon API process**. It does not generate sample sensor readings, market prices, radar tracks, trades, or scan results.

## Live data currently available

- `GET /api/status` — API process liveness and uptime
- `GET /api/telemetry` — public, read-only process uptime, cumulative CPU time, resident memory (Linux `/proc` when available), and server timestamp

The telemetry scope is the API process. When deployed in Docker, these readings describe the container process, not every host process or physical device. No market provider or external sensor is connected yet. Physical-device telemetry requires a device you control and its supported interface; market data requires a provider and credentials. Do not send API keys or passwords in chat.

The radar page redirects to the live telemetry page because no radar hardware/data source is connected. The app does not scan or disrupt wireless networks.

## Run locally

Run from the directory containing `app_server.py`. Keep the server running and open `http://127.0.0.1:8000` on the same computer.

### Linux or macOS

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export GORDON_AUTH_TOKEN="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')"
printf 'Local API token: %s\n' "$GORDON_AUTH_TOKEN"
.venv/bin/python -m uvicorn app_server:app --host 127.0.0.1 --port 8000
```

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:GORDON_AUTH_TOKEN = (& .\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(32))")
Write-Host "Local API token: $env:GORDON_AUTH_TOKEN"
.\.venv\Scripts\python -m uvicorn app_server:app --host 127.0.0.1 --port 8000
```

The telemetry page refreshes real process readings every five seconds without a login. `/api/telemetry` intentionally publishes only these low-sensitivity process metrics; `/api/status` remains protected by `GORDON_AUTH_TOKEN`.

The optional `monitoring_engine.py` polls `/api/status`. Set `GORDON_AUTH_TOKEN` and optionally `GORDON_API_URL` (defaults to `http://127.0.0.1:8000`) before running it.

## Deploy to a VPS with Docker and Caddy

1. Point a DNS `A` record for your domain to the VPS public IP. Allow inbound TCP ports 80 and 443 (and UDP 443 if you want HTTP/3).
2. Install Docker Engine and its Compose plugin using instructions for the VPS distribution.
3. Copy the project files to the VPS, then run:

   ```sh
   cp .env.example .env
   ```

4. Edit `.env`: set `GORDON_DOMAIN` to your real domain and `GORDON_AUTH_TOKEN` to a new random secret. Generate a token with `python3 -c 'import secrets; print(secrets.token_urlsafe(48))'`. Protect the file with `chmod 600 .env`; never commit it.
5. Start the service:

   ```sh
   docker compose up -d --build
   docker compose logs -f
   ```

Caddy obtains and renews HTTPS certificates when DNS and ports are configured correctly. Only Caddy's ports 80/443 are published; the API port stays on the private Compose network. Visit `https://your-domain/`.

The API uses one shared token, not per-user accounts. This is a minimal deployment baseline, not a production security review. Do not use it to manage money, vehicles, health data, or security operations.

## Deploy to Render

The included `render.yaml` is a Blueprint for a public web service. In Render, create a new Blueprint instance and connect this GitHub repository. Render will build the Docker image, create a generated `GORDON_AUTH_TOKEN`, and provide an `onrender.com` URL. The dashboard and `/api/telemetry` will be public; the public endpoint exposes only API-process uptime, CPU time, memory use, and timestamps. The free instance may spin down while idle, so the first request after inactivity may take longer.

This repository does not have access to your Render account. Complete the Blueprint creation in Render after merging this config; do not share the generated token in chat.

## Not implemented

This code does not provide biometric authentication, AI analysis, public market forecasting, hardware/RF/Bluetooth scanning, wireless disruption, aerospace/vehicle controls, a tamper-proof ledger, rollback, or post-quantum cryptography. Ed25519 is not post-quantum. The passphrase included earlier in the conversation should be treated as exposed and rotated if it was real.
