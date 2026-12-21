import json
import unittest

from http_server import Request, response_bytes
from main import TaskApi


class TaskApiTests(unittest.TestCase):
    def setUp(self):
        self.api = TaskApi()

    def request(self, method, target, body=b"", headers=None):
        return self.api.handle(Request(method, target, headers or {}, body))

    def test_create_and_get_task(self):
        status, task = self.request(
            "POST", "/tasks", json.dumps({"title": "Learn sockets"}).encode(), {"content-type": "application/json"}
        )
        self.assertEqual(status, 201)
        self.assertEqual(task["id"], 1)
        self.assertEqual(self.request("GET", "/tasks/1")[1], task)

    def test_invalid_task_is_rejected(self):
        with self.assertRaisesRegex(Exception, "title"):
            self.request("POST", "/tasks", b"{}", {"content-type": "application/json"})

    def test_response_is_valid_http(self):
        raw = response_bytes(200, {"status": "ok"})
        self.assertTrue(raw.startswith(b"HTTP/1.1 200 OK\r\n"))
        self.assertIn(b'"status": "ok"', raw)


if __name__ == "__main__":
    unittest.main()
