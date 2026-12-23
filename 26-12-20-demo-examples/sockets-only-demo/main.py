# Domain layer: this file decides what the parsed HTTP request means. The
# socket lifecycle and byte-level protocol are kept in http_server.py.

import argparse
import json
import threading
from urllib.parse import parse_qs, urlsplit

from http_server import HttpError, Request, serve


class TaskApi:
    # The transport calls this application after it has completed the
    # diagram's "read request bytes" step.

    def __init__(self, initial_tasks: list[dict[str, object]] | None = None) -> None:
        self._tasks = list(initial_tasks or [])
        self._lock = threading.Lock()

    def handle(self, request: Request) -> tuple[int, object]:
        url = urlsplit(request.target)
        path = url.path.rstrip("/") or "/"

        if request.method == "GET" and path == "/":
            return 200, {
                "name": "sockets-only-demo",
                "message": "An HTTP API needs no framework, but parsing HTTP is still work.",
                "endpoints": [
                    "GET /health",
                    "GET /tasks",
                    "POST /tasks",
                    "GET /tasks/{id}",
                    "DELETE /tasks/{id}",
                ],
            }
        if request.method == "GET" and path == "/health":
            return 200, {"status": "ok"}

        if path == "/tasks":
            if request.method == "GET":
                return self.list_tasks(url.query)
            if request.method == "POST":
                return self.create_task(request)

        if path.startswith("/tasks/"):
            task_id = path.removeprefix("/tasks/")
            if not task_id.isdigit() or not task_id:
                raise HttpError(404, "task not found")
            if request.method == "GET":
                return self.get_task(int(task_id))
            if request.method == "DELETE":
                return self.delete_task(int(task_id))

        raise HttpError(404, "route not found")

    def list_tasks(self, query: str) -> tuple[int, object]:
        filters = parse_qs(query)
        completed = filters.get("completed", [None])[0]
        if completed not in (None, "true", "false"):
            raise HttpError(400, "completed must be true or false")
        with self._lock:
            tasks = list(self._tasks)
        if completed is not None:
            wanted = completed == "true"
            tasks = [task for task in tasks if task["completed"] is wanted]
        return 200, {"tasks": tasks}

    def create_task(self, request: Request) -> tuple[int, object]:
        data = read_json(request)
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            raise HttpError(422, "title must be a non-empty string")
        with self._lock:
            task = {
                "id": len(self._tasks) + 1,
                "title": title.strip(),
                "completed": False,
            }
            self._tasks.append(task)
        return 201, task

    def get_task(self, task_id: int) -> tuple[int, object]:
        with self._lock:
            task = next((task for task in self._tasks if task["id"] == task_id), None)
        if task is None:
            raise HttpError(404, "task not found")
        return 200, task

    def delete_task(self, task_id: int) -> tuple[int, object]:
        with self._lock:
            for index, task in enumerate(self._tasks):
                if task["id"] == task_id:
                    self._tasks.pop(index)
                    return 204, None
        raise HttpError(404, "task not found")


def read_json(request: Request) -> dict[str, object]:
    if request.headers.get("content-type", "").split(";", 1)[0] != "application/json":
        raise HttpError(415, "content-type must be application/json")
    try:
        value = json.loads(request.body)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise HttpError(400, "request body must be valid JSON") from error
    if not isinstance(value, dict):
        raise HttpError(422, "request body must be a JSON object")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Task API domain code for the sockets-only HTTP demo"
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8818)
    args = parser.parse_args()
    # Seed the runnable demo so opening /tasks in a browser immediately shows
    # the API output instead of an empty collection.
    demo_tasks = [
        {"id": 1, "title": "Open this API in a browser", "completed": True},
        {"id": 2, "title": "Send a request with curl or requests", "completed": False},
    ]
    serve(TaskApi(demo_tasks).handle, args.host, args.port)


if __name__ == "__main__":
    main()
