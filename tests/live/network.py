"""A CONNECT gate interrupts actual upstream traffic without replacing responses."""

import os
import select
import socket
import socketserver
import threading
from urllib.parse import urlparse
from urllib.request import getproxies


class WeatherGate(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, allowed_hosts=()):
        self.blocked = threading.Event()
        self.allowed_hosts = {"api.open-meteo.com", "geocoding-api.open-meteo.com", *allowed_hosts}
        self.upstream = getproxies().get("https")
        host = "0.0.0.0" if os.environ.get("LIVE_CONTAINER_IMAGE") else "127.0.0.1"
        super().__init__((host, 0), Tunnel)
        self.thread = threading.Thread(target=self.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.shutdown()
        self.server_close()
        self.thread.join()


class Tunnel(socketserver.BaseRequestHandler):
    def handle(self):
        try:
            self.forward()
        except (OSError, ValueError):
            pass

    def forward(self):
        client = self.request
        client.settimeout(10)
        header = b""
        while b"\r\n\r\n" not in header and len(header) < 16384:
            chunk = client.recv(4096)
            if not chunk:
                return
            header += chunk
        method, target, _ = header.split(b"\r\n", 1)[0].decode().split()
        host, port = target.rsplit(":", 1)
        weather_host = host in ("api.open-meteo.com", "geocoding-api.open-meteo.com")
        if (
            method != "CONNECT"
            or host not in self.server.allowed_hosts
            or (weather_host and self.server.blocked.is_set())
        ):
            client.sendall(b"HTTP/1.1 502 Bad Gateway\r\nContent-Length: 0\r\n\r\n")
            return
        proxy = urlparse(self.server.upstream) if self.server.upstream else None
        address = (proxy.hostname, proxy.port or 80) if proxy else (host, int(port))
        with socket.create_connection(address, timeout=10) as upstream:
            if proxy:
                upstream.sendall(header)
            else:
                client.sendall(b"HTTP/1.1 200 Connection established\r\n\r\n")
            while not (weather_host and self.server.blocked.is_set()):
                ready, _, _ = select.select([client, upstream], [], [], 0.2)
                for source in ready:
                    data = source.recv(65536)
                    if not data:
                        return
                    destination = upstream if source is client else client
                    destination.sendall(data)
