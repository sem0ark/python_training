# Transport layer for the diagram: accept a client, read HTTP bytes, write
# response bytes, and close the connection. No framework is involved.

import socket
import threading
from dataclasses import dataclass
from typing import Callable


MAX_HEADERS = 16_384
MAX_BODY = 1_048_576


@dataclass
class Request:
    method: str
    target: str
    headers: dict[str, str]
    body: bytes


class HttpError(Exception):
    def __init__(self, status: int, message: str) -> None:
        self.status = status
        self.message = message


Application = Callable[[Request], tuple[int, object]]


def read_request(conn: socket.socket) -> Request:
    # The client has connected and sent bytes; turn those bytes into a request
    # object before handing control to the application/domain layer.
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            raise HttpError(400, "empty request")
        data += chunk
        if len(data) > MAX_HEADERS:
            raise HttpError(431, "request headers too large")

    header_bytes, body = data.split(b"\r\n\r\n", 1)
    lines = header_bytes.decode("iso-8859-1").split("\r\n")
    request_line = lines[0].split(" ")
    if len(request_line) != 3 or request_line[2] not in ("HTTP/1.0", "HTTP/1.1"):
        raise HttpError(400, "malformed request line")

    method, target, _ = request_line
    headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" not in line:
            raise HttpError(400, "malformed header")
        name, value = line.split(":", 1)
        headers[name.strip().lower()] = value.strip()

    try:
        content_length = int(headers.get("content-length", "0"))
    except ValueError as error:
        raise HttpError(400, "content-length must be an integer") from error
    if content_length < 0 or content_length > MAX_BODY:
        raise HttpError(413, "request body too large")
    while len(body) < content_length:
        chunk = conn.recv(min(4096, content_length - len(body)))
        if not chunk:
            raise HttpError(400, "request body ended before content-length")
        body += chunk
    return Request(method, target, headers, body[:content_length])


def response_bytes(status: int, payload: object) -> bytes:
    import json

    reason = {
        200: "OK",
        201: "Created",
        204: "No Content",
        400: "Bad Request",
        404: "Not Found",
        413: "Payload Too Large",
        415: "Unsupported Media Type",
        422: "Unprocessable Entity",
        431: "Request Header Fields Too Large",
        500: "Internal Server Error",
    }.get(status, "Internal Server Error")
    body = b"" if payload is None else json.dumps(payload).encode("utf-8")
    headers = [
        f"HTTP/1.1 {status} {reason}",
        "Server: sockets-only-demo",
        "Connection: close",
        f"Content-Length: {len(body)}",
    ]
    if body:
        headers.append("Content-Type: application/json")
    return ("\r\n".join(headers) + "\r\n\r\n").encode() + body


def handle_connection(conn: socket.socket, application: Application) -> None:
    # One worker handles one diagram cycle. The context manager closes the
    # client socket after the response is sent.
    with conn:
        try:
            request = read_request(conn)
            status, payload = application(request)
        except HttpError as error:
            status, payload = error.status, {"error": error.message}
        except Exception:
            status, payload = 500, {"error": "internal server error"}
        conn.sendall(response_bytes(status, payload))


def serve(application: Application, host: str, port: int) -> None:
    # Create the listening socket, then repeat the diagram's accept step for
    # every client. A thread lets the next client connect while this request
    # is being handled.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        print(f"Listening on http://{host}:{port}")
        while True:
            conn, address = server.accept()
            thread = threading.Thread(
                target=handle_connection, args=(conn, application), daemon=True
            )
            thread.start()
            print(f"{address[0]} connected")
