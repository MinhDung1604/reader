# Reader

A small self-hosted reader for my manga and book library (`.cbz` and `.pdf`), built as a hands-on way to learn how web services and networking fit together.

**This is a personal learning project, not a polished product.** I built it to practise writing a small web API, serving it to my own devices from anywhere, and to start a path toward homelabbing: eventually moving it onto a separate always-on machine at home. You're welcome to read the code or borrow ideas, but it's not meant to be cloned and deployed by anyone else.

## What I wanted to learn

- Designing a small HTTP API and the frontend that consumes it (FastAPI + a single static HTML file, no build step).
- Serving binary content efficiently: streaming images from inside zip archives, rendering PDF pages on demand, cache headers, prefetching the next page.
- How to reach a service on my own machine from my phone without opening router ports. I tried two ways (see [Networking](#networking-how-i-reach-it-from-anywhere)).
- Handling untrusted input: titles are only served if they match a file actually present in the library, so a crafted URL can't walk the filesystem.
- Basic testing with pytest and keeping secrets and personal content out of the repo.

## Features

- CBZ and PDF support (PDF pages rasterised with [PyMuPDF](https://pymupdf.readthedocs.io/) at 150 DPI)
- Natural page ordering, so `page2` comes before `page10`
- Resume where I left off: per-title progress and a "Continue" link, stored in `localStorage`
- Long titles split into 50-page parts
- Click, arrow keys/space, touch-swipe navigation, and click-to-jump on the page counter
- Persistent dark mode

## Networking: how I reach it from anywhere

The app listens on port 8000 on my machine. The goal is to use it from my phone on any network without port forwarding on my router or exposing it to the public internet.

### First attempt: Cloudflare quick tunnel

`cloudflared tunnel --url http://127.0.0.1:8000` gives a temporary public `trycloudflare.com` URL in one command. It's great for a quick test, but the URL changes each run and anyone who has it can open the app, since there's no authentication.

### Current setup: Tailscale Funnel on the Windows host

[Tailscale](https://tailscale.com/) gives each of my devices a stable name on a private WireGuard-based network (a "tailnet"). The reader runs inside WSL2 (Ubuntu) on a Windows PC, and I installed the regular **Tailscale Windows app** on the PC rather than inside WSL.

From PowerShell on the Windows side:

```powershell
winget install Tailscale.Tailscale
tailscale funnel --bg 8000
tailscale funnel status
```

`tailscale funnel` publishes `localhost:8000` at an HTTPS URL of the form `https://<pc-name>.<tailnet>.ts.net`, with a certificate handled by Tailscale. WSL2 forwards the port from its Linux side to the Windows host, so the Funnel proxy reaches uvicorn at `localhost:8000`.

```
phone / any browser ──HTTPS──> Tailscale Funnel ──> Windows PC ──> WSL2 ──> uvicorn :8000
```

Because the Funnel is started with `--bg`, it keeps running in the background; it isn't tied to `./run-reader.sh`. The URL works whenever the PC is on and the app is running.

**Important: Funnel is public.** Unlike `tailscale serve`, which is limited to my own devices, anyone who has the URL can open the reader. The app currently has no login of its own (see limitations), so I only host files I own and don't share the link. Planned fix: add authentication (see [Roadmap](#roadmap)) or switch to `tailscale serve` (tailnet-only).

What I learned: WSL2 sits behind its own virtual NAT, so "which machine is this port actually on?" matters (I also went through Windows firewall rules and `netsh portproxy` while debugging reachability). Running Tailscale on the Windows side avoids a second network daemon inside WSL, and Funnel avoids router port forwarding entirely.

## Roadmap

The frontend is deliberately basic: the point of this project is the backend and networking side, so that's where I'll spend the effort.

- [ ] **Login and authentication**: password login with hashed passwords (argon2/bcrypt), session cookies or JWTs, protected API routes, and rate limiting on login attempts. This is the first priority since the app is currently exposed through Funnel.
- [ ] **Authorization**: per-user libraries and per-user reading progress stored on the server, so progress syncs between devices.
- [ ] **HTTPS and security headers**: understand what Funnel terminates for me versus what the app is responsible for.
- [ ] **Move to a dedicated home server**: run it on a separate always-on machine and manage it like a small server, using systemd or Docker, with logs and automatic restarts.
- [ ] **Homelab base**: host other services behind the same tailnet and try a reverse proxy such as Caddy or Nginx.
- [ ] **Basic ops**: backups of the library and database, simple monitoring, and CI that runs the tests on each push.

## Running it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# put .cbz / .pdf files in manga/
uvicorn main:app --port 8000
```

Then open <http://localhost:8000>. `run-reader.sh` runs the same thing with timestamped logs.

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | The reader UI |
| GET | `/manga` | Available titles |
| GET | `/manga/{name}` | `{"pages": N}` |
| GET | `/manga/{name}/{i}` | Page `i` (0-indexed) as an image |

`OPENAPI_URL` in `.env` can be set empty to hide the auto-generated API docs.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests build a throwaway CBZ and PDF, so no real library is needed.

## Known limitations

- No authentication. While exposed via Tailscale Funnel, anyone with the URL can read the library. Next step: a login layer (see [Roadmap](#roadmap)).
- Reading progress lives in each browser's `localStorage`, so it doesn't sync between devices.
- The library is not included. I only run it with files I own or have the right to read.

## License

[MIT](LICENSE)
