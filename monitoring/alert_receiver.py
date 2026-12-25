import json
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger("greengrid-alerts")


class AlertHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/alerts":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)

        try:
            payload = json.loads(body)

            logger.warning(
                "ALERT NOTIFICATION: status=%s alerts=%s",
                payload.get("status"),
                json.dumps(payload.get("alerts", [])),
            )

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Alert received")

        except (json.JSONDecodeError, ValueError):
            self.send_error(400, "Invalid alert payload")

    def log_message(self, format, *args):
        logger.info(format, *args)


server = HTTPServer(("0.0.0.0", 8080), AlertHandler)

logger.info("GreenGrid alert receiver started on port 8080")

server.serve_forever()
