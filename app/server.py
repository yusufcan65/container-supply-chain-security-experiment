
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

APP_NAME = "container-security-experiment"
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
SOURCE_BRANCH = "s3-untrusted-source"


class RequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/health":
            response = {"status": "healthy"}
            status_code = 200

        elif self.path == "/":
            response = {
                "application": APP_NAME,
                "version": APP_VERSION,
                "source_branch": SOURCE_BRANCH
            }
            status_code = 200

        else:
            response = {"error": "not found"}
            status_code = 404

        body = json.dumps(response).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), RequestHandler)
    print(f"Starting {APP_NAME} version {APP_VERSION}", flush=True)
    server.serve_forever()
