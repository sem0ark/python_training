## Sockets-only HTTP API

This is a deliberately small demonstration that an HTTP API does not require a
framework. The server uses only Python's standard library and a TCP socket. It
manually handles the same basic layers a framework usually hides:

1. Accept a TCP connection.
2. Read and parse an HTTP request.
3. Route the method and path.
4. Decode JSON and validate input.
5. Serialize an HTTP response.

It is educational code, not a replacement for a production HTTP server. It
supports one request per connection and stores tasks in memory.

## Run

```sh
python main.py
```

The server listens on `http://127.0.0.1:8000` by default. Use `--port` to
choose another port.

The runnable server starts with two sample tasks, so opening
`http://127.0.0.1:8000/tasks` in a browser immediately displays JSON data.

## Try the API

```sh
curl http://127.0.0.1:8000/
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/tasks \
  -H 'content-type: application/json' \
  -d '{"title":"Read the raw HTTP request"}'
curl http://127.0.0.1:8000/tasks
curl http://127.0.0.1:8000/tasks/1
curl -X DELETE http://127.0.0.1:8000/tasks/1
```

The task API also supports `GET /tasks?completed=true` and
`GET /tasks?completed=false`.

## Test

```sh
python -m unittest -v
```

To exercise the running server with a real HTTP client and request logging,
install `requests` in your environment and run:

```sh
python requests_demo.py
```

Use `--base-url` when the server is listening on another host or port.

For comparison, inspect `main.py` next to any framework-based API: the
framework mainly packages these repetitive protocol and application concerns.
