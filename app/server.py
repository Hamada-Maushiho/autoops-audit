from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os

class PaymentHealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {
            "service": "alto-mock-payment-api",
            "status": "HEALTHY",
            "pod_name": os.getenv("HOSTNAME", "local-container")
        }
        self.wfile.write(json.dumps(response).encode('utf-8'))

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 8080), PaymentHealthHandler)
    print("Payment API berjalan di port 8080...")
    server.serve_forever()
