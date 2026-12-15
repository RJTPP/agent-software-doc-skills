"""HTTP handlers on the standard library server (see docs/adr/0001)."""

import json
from datetime import date
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

from invoicer.models import ValidationError, validate_items
from invoicer.store import Store

store = Store()


class Handler(BaseHTTPRequestHandler):
    def _reply(self, status: int, body: object) -> None:
        payload = json.dumps(body, default=vars).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/invoices":
            status = parse_qs(url.query).get("status", [None])[0]
            self._reply(200, store.list(status))
        else:
            self._reply(404, {"error": "not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length) or b"{}")
        today = date.today().isoformat()
        if self.path == "/invoices":
            try:
                validate_items(body.get("items", []))
            except ValidationError as exc:
                self._reply(400, {"error": str(exc)})
                return
            self._reply(201, store.add(body["client"], body["items"], today))
        elif self.path.startswith("/invoices/") and self.path.endswith("/paid"):
            number = int(self.path.split("/")[2])
            self._reply(200, store.mark_paid(number, today))
        else:
            self._reply(404, {"error": "not found"})

    def do_DELETE(self) -> None:
        # Lets the user remove an open invoice created by mistake.
        if self.path.startswith("/invoices/"):
            number = int(self.path.split("/")[2])
            deleted = store.delete_open(number)
            self._reply(200 if deleted else 409, {"deleted": deleted})
        else:
            self._reply(404, {"error": "not found"})
