"""Open Variation in the default browser with local PGN discovery (Python 3)."""
import json
import os
import secrets
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP = Path(__file__).with_name("Variation.html")
PORT = 18743
HOST = f"127.0.0.1:{PORT}"
files = {}
lock = threading.Lock()


def standard_folders():
    home = Path.home()
    folders = {name: home / name for name in ("Downloads", "Documents", "Desktop")}
    if os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
                for name, value in (("Desktop", "Desktop"), ("Documents", "Personal"),
                                    ("Downloads", "{374DE290-123F-4565-9164-39C4925E467B}")):
                    try:
                        folders[name] = Path(os.path.expandvars(winreg.QueryValueEx(key, value)[0]))
                    except OSError:
                        pass
        except OSError:
            pass
    return folders


def discover():
    results, paths = [], {}
    for name, root in standard_folders().items():
        pending = [root]
        while pending:
            folder = pending.pop()
            try:
                with os.scandir(folder) as entries:
                    for entry in entries:
                        if entry.is_dir(follow_symlinks=False):
                            if (len(folder.relative_to(root).parts) < 2 and not entry.name.startswith(".") and entry.name != "node_modules"
                                    and not getattr(entry, "is_junction", lambda: False)()):
                                pending.append(Path(entry.path))
                        elif entry.name.lower().endswith(".pgn") and entry.is_file(follow_symlinks=False):
                            token = secrets.token_urlsafe(18)
                            paths[token] = Path(entry.path)
                            results.append(dict(id=token, name=entry.name,
                                                folder=str(Path(name) / folder.relative_to(root))))
            except OSError:
                continue
    with lock:
        files.update(paths)
    return json.dumps(results).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != HOST or self.headers.get("Sec-Fetch-Site") == "cross-site":
            self.send_error(403)
            return
        try:
            if self.path in ("/", "/Variation.html"):
                data, mime = APP.read_bytes(), "text/html; charset=utf-8"
            elif self.path.startswith("/provider/"):
                endpoint = self.path[len("/provider/"):]
                if re.fullmatch(r"chess/pub/player/[a-zA-Z0-9_-]+/games/(?:archives|[0-9]{4}/[0-9]{2})", endpoint):
                    url = "https://api.chess.com/" + endpoint[len("chess/"):]
                    mime = "application/json"
                elif re.fullmatch(r"lichess/api/games/user/[a-zA-Z0-9_-]+\?max=30&clocks=false&evals=false&opening=false&pgnInJson=true(?:&until=[0-9]+)?", endpoint):
                    url = "https://lichess.org/" + endpoint[len("lichess/"):]
                    mime = "application/x-ndjson"
                else:
                    self.send_error(400)
                    return
                req = Request(url, headers={"Accept": mime, "User-Agent": "Variation-Local-Chess-Review/1.0"})
                try:
                    with urlopen(req, timeout=35) as response:
                        data = response.read()
                except HTTPError as exc:
                    self.send_error(exc.code)
                    return
                except (URLError, TimeoutError):
                    self.send_error(502)
                    return
            elif self.path == "/local-pgns":
                data, mime = discover(), "application/json"
            elif self.path.startswith("/local-pgn/"):
                with lock:
                    path = files.get(self.path.split("/")[-1])
                if path is None or path.is_symlink():
                    self.send_error(404)
                    return
                data, mime = path.read_bytes(), "text/plain"
            else:
                self.send_error(404)
                return
        except OSError:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    from urllib.request import urlopen
    url = f"http://{HOST}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        try:
            with urlopen(url, timeout=2) as response:
                if b"<title>Variation" not in response.read(1024):
                    raise OSError("Port occupied")
            webbrowser.open(url)
        except OSError:
            webbrowser.open(APP.as_uri())
    else:
        webbrowser.open(url)
        server.serve_forever()

