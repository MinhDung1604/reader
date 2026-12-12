import io
import zipfile

import pymupdf
import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "MANGA_DIR", tmp_path)

    # CBZ with pages deliberately named so natural sort matters (2 before 10)
    with zipfile.ZipFile(tmp_path / "book.cbz", "w") as z:
        for n in (10, 2, 1):
            z.writestr(f"{n}.png", f"img{n}".encode())

    doc = pymupdf.open()
    for _ in range(3):
        doc.new_page().insert_text((72, 72), "hello")
    doc.save(tmp_path / "doc.pdf")
    doc.close()
    return TestClient(main.app)


def test_natural_sort():
    assert sorted(["p10", "p2", "p1"], key=main.natural_key) == ["p1", "p2", "p10"]


def test_list(client):
    assert set(client.get("/manga").json()) == {"book", "doc"}


def test_page_counts(client):
    assert client.get("/manga/book").json() == {"pages": 3}
    assert client.get("/manga/doc").json() == {"pages": 3}


def test_cbz_pages_in_natural_order(client):
    assert client.get("/manga/book/1").content == b"img2"


def test_pdf_page_is_png(client):
    r = client.get("/manga/doc/0")
    assert r.headers["content-type"] == "image/png"


@pytest.mark.parametrize("path", ["/manga/nope", "/manga/book/99", "/manga/doc/-1"])
def test_not_found(client, path):
    assert client.get(path).status_code == 404
