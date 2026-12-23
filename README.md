# nginx-reverse-proxy-stack

A minimal Docker Compose stack: **nginx as a reverse proxy** in front of a
tiny example API written with the **Python standard library only** (no pip
dependencies). It demonstrates the usual production shape — only nginx is
published to the host, the API is reachable solely through the proxy on the
internal Compose network, both services have healthchecks, and proxied
traffic is rate-limited per client IP.

## Layout

```
docker-compose.yml      nginx + api services, healthchecks, internal network
nginx/nginx.conf        upstream, proxy headers/timeouts, rate limit, /healthz
api/app.py              example API (stdlib http.server): /, /health, /api/hello
api/Dockerfile          python:3.12-slim, non-root user, HEALTHCHECK
scripts/healthcheck.sh  poll /health through nginx until it returns 200
tests/test_app.py       unittest suite for the API (real socket, stdlib only)
.env.example            placeholder config (NGINX_PORT)
```

## Run it

Requires Docker with the Compose plugin.

```sh
cp .env.example .env        # optional; defaults work without it
docker compose up --build
```

Then:

```sh
curl http://localhost:8080/health       # proxied to the API -> {"status": "ok"}
curl http://localhost:8080/api/hello
curl http://localhost:8080/healthz      # answered by nginx itself -> ok
./scripts/healthcheck.sh                # retries until /health returns 200
docker compose down
```

Set `NGINX_PORT` in `.env` to publish nginx on a different host port.

## What nginx does here

- `upstream api_backend` pointing at the Compose service `api:8000`, with
  keepalive connections.
- Forwards `Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto`.
- Per-IP rate limit: `10r/s` sustained, `burst=20`, excess gets HTTP 429
  (`limit_req_zone` + `limit_req_status`).
- `client_max_body_size 1m`, connect/read/send timeouts, `server_tokens off`,
  and basic security headers (`X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`).
- `GET /healthz` is answered by nginx directly, so its container healthcheck
  does not depend on the API; `GET /health` is proxied and proves the whole
  chain. nginx waits for the API to be `service_healthy` before starting.

## Run the API without Docker

```sh
python3 api/app.py                  # HOST/PORT env vars, default 0.0.0.0:8000
curl http://localhost:8000/health
python3 -m unittest discover -s tests -v
```

## Verification status (honest)

What has actually been checked, and what has not:

- ✅ `docker-compose.yml` parses as valid YAML with the expected
  services/networks (checked with Python + PyYAML).
- ✅ `scripts/healthcheck.sh` passes `bash -n`.
- ✅ The example API runs locally under plain `python3` and `GET /health`
  returns HTTP 200 `{"status": "ok"}`; the unittest suite passes against a
  real socket.
- ⚠️ **`docker compose up` has NOT been verified end-to-end** — the machine
  this was written on has no Docker installed, so the images were never
  built and nginx never actually proxied a request in this environment.
  The Compose file and `nginx.conf` follow the documented formats, but treat
  the first `docker compose up --build` on a Docker host as the real test.
  If nginx fails to start, `docker compose logs nginx` and
  `docker compose exec nginx nginx -t` are the first places to look.

## Limitations

- Plain HTTP only. For anything public, terminate TLS (certificates, a 443
  server block, HSTS) in front of or inside nginx.
- The API is a demo: no auth, no persistence, no request-body handling
  (POST returns 405), single-process `ThreadingHTTPServer`. Replace
  `api/` with a real service; the proxy side stays the same.
- The rate limit is per-IP and in-memory per nginx instance — a starting
  point, not a substitute for real abuse protection.
- No log rotation, metrics, or tracing beyond nginx's default access log.

## License

[MIT](LICENSE)
