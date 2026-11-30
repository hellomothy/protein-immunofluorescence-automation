"""Optional JSON HTTP service for the plate-controller side."""

from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .plate_controller_client import PlateController, PlateStatus, SimulationPlateController


class PlateService:
    def __init__(self, controller: PlateController, host: str = "127.0.0.1", port: int = 8765):
        self.controller = controller
        self.server = ThreadingHTTPServer((host, port), self._handler())

    def _handler(self):
        controller = self.controller

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args) -> None:
                return

            def send_json(self, body: dict, code: int = 200) -> None:
                data = json.dumps(body).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def read_payload(self) -> dict:
                length = int(self.headers.get("Content-Length", "0"))
                return json.loads(self.rfile.read(length)) if length else {}

            def do_GET(self) -> None:
                if self.path == "/status":
                    self.send_json({"ok": True, "status": vars(controller.get_status())})
                else:
                    self.send_json({"ok": False, "error": "Unknown endpoint"}, 404)

            def do_POST(self) -> None:
                payload = self.read_payload()
                try:
                    if self.path == "/status":
                        status = controller.get_status()
                    elif self.path == "/home":
                        status = controller.home(payload.get("timeout_s", 60.0))
                    elif self.path == "/move":
                        status = controller.move_to(payload["roll"], payload["pitch"], payload.get("timeout_s", 60.0))
                    elif self.path == "/rock":
                        status = controller.start_rocking(payload["amplitude"], payload["cycles"],
                                                          payload.get("timeout_s", 120.0))
                    elif self.path == "/stop":
                        status = controller.stop()
                    elif self.path == "/wait":
                        status = controller.wait_until_settled(payload.get("timeout_s", 60.0))
                    else:
                        self.send_json({"ok": False, "error": "Unknown endpoint"}, 404)
                        return
                    self.send_json({"ok": True, "status": vars(status)})
                except Exception as exc:
                    self.send_json({"ok": False, "error": str(exc)}, 500)

        return Handler

    def serve_forever(self) -> None:
        self.server.serve_forever()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


if __name__ == "__main__":
    service = PlateService(SimulationPlateController())
    try:
        service.serve_forever()
    finally:
        service.close()
