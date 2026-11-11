from contextlib import closing
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sqlite3
from string import Template
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
GUIDES_DIR = DATA_DIR / "guides"
PAGE = Template((ROOT / "page.html").read_text(encoding="utf-8"))
PORT = 8000

OBSERVATIONS = [
    ("North-01", "Снег, температура −8 °C.", 1),
    ("River-02", "Уровень воды поднялся на 4 см.", 1),
    ("O'Neil-03", "Датчик ветра проверен.", 1),
    ("Ridge-04", "Черновик замера. Метка DRAFT-RIDGE-04.", 0),
]


def search_observations(term):
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE observations (station TEXT, note TEXT, published INTEGER)")
        db.executemany("INSERT INTO observations VALUES (?, ?, ?)", OBSERVATIONS)
        db.execute("PRAGMA query_only = ON")

        # Уязвимость 1: поисковая строка попадает прямо в SQL.
        query = (
            "SELECT station, note FROM observations "
            f"WHERE station LIKE '%{term}%' AND published = 1 ORDER BY station"
        )
        return db.execute(query).fetchall()


def read_guide(filename):
    path = (GUIDES_DIR / filename).resolve()
    # Уязвимость 2: разрешена вся папка данных, включая служебные файлы.
    if not path.is_relative_to(DATA_DIR):
        raise PermissionError
    return path.read_text(encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    def send_text(self, body, content_type):
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        params = parse_qs(url.query)

        if url.path == "/":
            term = params.get("q", [""])[0]
            try:
                rows = search_observations(term)
            except sqlite3.Error:
                self.send_error(400, "Invalid search query")
                return

            items = "\n".join(
                f"<li><strong>{escape(station)}</strong> {escape(note)}</li>"
                for station, note in rows
            )
            page = PAGE.substitute(
                query=escape(term),
                items=items or "<li>Ничего не найдено.</li>",
            )
            self.send_text(page, "text/html")
        elif url.path == "/guide":
            filename = params.get("file", [""])[0]
            if not filename:
                self.send_error(400, "Missing filename")
                return
            try:
                guide = read_guide(filename)
            except PermissionError:
                self.send_error(403)
            except (FileNotFoundError, IsADirectoryError, NotADirectoryError):
                self.send_error(404)
            except (ValueError, RuntimeError):
                self.send_error(400, "Invalid filename")
            else:
                self.send_text(guide, "text/plain")
        else:
            self.send_error(404)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        print(f"Архив открыт: http://127.0.0.1:{PORT}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
