from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import triage as triage

ASSETS = {"/", "/index.html", "/app.js", "/style.css", "/motion.css", "/motion.js"}

examples = json.loads(triage.DATA.read_text(encoding="utf-8"))
model = triage.Classifier(examples["train"])


def run_demo(tool, data):
    if tool != "triage" or not isinstance(data, dict):
        raise ValueError("Invalid input or endpoint.")
    message = data.get("message")
    if not isinstance(message, str) or not 1 <= len(message.strip()) <= 500:
        raise ValueError("Enter a request between 1 and 500 characters.")
    return {"route": model.predict(message), "evaluation": triage.evaluate(model, examples["holdout"])}

class Handler(SimpleHTTPRequestHandler):
    def reply(self, status, value):
        body = json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ASSETS:
            self.send_error(404)
        else:
            super().do_GET()

    def do_POST(self):
        if self.headers.get("Host") != "127.0.0.1:8012" or self.headers.get(
            "Origin", "http://127.0.0.1:8012"
        ) != "http://127.0.0.1:8012":
            self.reply(403, {"error": "Open the local workbench at http://127.0.0.1:8012."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 48_000 or self.headers.get_content_type() != "application/json":
                raise ValueError("Expected a small JSON request.")
            payload = json.loads(self.rfile.read(length))
            tool = self.path.removeprefix("/api/")
            if tool == self.path:
                raise ValueError("Unknown endpoint.")
            value = run_demo(tool, payload)
        except (ValueError, TypeError) as error:
            self.reply(400, {"error": str(error)})
        else:
            self.reply(200, value)


if __name__ == "__main__":
    handler = partial(Handler, directory=Path(__file__).resolve().parent)
    with ThreadingHTTPServer(("127.0.0.1", 8012), handler) as server:
        print("Campus Request Triage is ready at http://127.0.0.1:8012", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
