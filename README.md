# Reader

A lightweight, self-hosted web reader for manga and books. Drop `.cbz` and `.pdf` files into a folder and read them in any browser, on desktop or phone, with your place saved automatically.

The backend is a small [FastAPI](https://fastapi.tiangolo.com/) service that renders pages on demand. The frontend is a single dependency-free HTML file.

## Features

- **CBZ and PDF support**: CBZ pages are streamed straight from the archive. PDF pages are rasterised on the fly with [PyMuPDF](https://pymupdf.readthedocs.io/) at 150 DPI.
- **Natural page ordering**: `page2` sorts before `page10`, so poorly named archives still read correctly.
- **Resume where you left off**: progress per title and a "Continue" link are stored in the browser's `localStorage`.
- **Chunked reading**: long titles are split into parts of 50 pages for easier navigation.
- **Comfortable controls**: click left/right, arrow keys or space, touch swipe, and click the page counter to jump to a page.
- **Dark mode**: toggle is remembered between visits.
- **Fast**: the next page is prefetched and page responses are cacheable.
- **Remote access ready**: works behind a tunnel such as [cloudflared](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/) to read from your phone.

## Quick start

```bash
git clone https://github.com/<your-username>/reader.git
cd reader

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env          # optional settings
cp ~/some/book.cbz manga/     # add your own files

uvicorn main:app --port 8000
```

Open <http://localhost:8000>. `./run-reader.sh` does the last step with timestamped logs.

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | The reader UI |
| GET | `/manga` | List of available titles |
| GET | `/manga/{name}` | `{"pages": N}` for a title |
| GET | `/manga/{name}/{i}` | Page `i` (0-indexed) as an image |

Only files that exist in `manga/` as `.cbz` or `.pdf` are served; any other name returns 404, which also rules out path traversal.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAPI_URL` | `/openapi.json` | Set to an empty value to hide the auto-generated API docs when exposing the app publicly |

## Development

```bash
pip install -r requirements-dev.txt
pytest
```

The tests build a throwaway CBZ and PDF, so no real library is needed.

## Project layout

```
main.py             FastAPI app: listing, page counts, page rendering
index.html          Single-file frontend (no build step)
run-reader.sh       Start script with timestamped logs
tests/              pytest suite
manga/              Your library (git-ignored)
```

## Notes

The app has no authentication. If you expose it to the internet, put it behind an access layer (for example Cloudflare Access) and only host files you have the right to read.

## License

[MIT](LICENSE)
