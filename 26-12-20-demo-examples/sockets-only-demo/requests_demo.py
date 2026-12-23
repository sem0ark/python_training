import argparse
import logging

import requests


logger = logging.getLogger("requests-demo")


def call(session: requests.Session, method: str, url: str, **kwargs) -> requests.Response:
    # Log the client-side version of the diagram: send a request, receive the
    # server's response, and make the raw API interaction visible.
    logger.info("%s %s", method, url)
    response = session.request(method, url, timeout=5, **kwargs)
    logger.info("<- %s %s", response.status_code, response.text or "<empty>")
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="Exercise the sockets-only API with requests")
    parser.add_argument("--base-url", default="http://127.0.0.1:8818")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    base_url = args.base_url.rstrip("/")

    with requests.Session() as session:
        response = call(session, "GET", f"{base_url}/")
        response.raise_for_status()

        response = call(session, "GET", f"{base_url}/health")
        response.raise_for_status()

        response = call(session, "POST", f"{base_url}/tasks", json={"title": "Follow the request cycle"})
        response.raise_for_status()
        task_id = response.json()["id"]

        response = call(session, "GET", f"{base_url}/tasks/{task_id}")
        response.raise_for_status()

        response = call(session, "GET", f"{base_url}/tasks?completed=false")
        response.raise_for_status()

        # These statuses are intentional: they demonstrate API validation and
        # the response path for resources that do not exist.
        invalid = call(session, "POST", f"{base_url}/tasks", json={})
        assert invalid.status_code == 422

        deleted = call(session, "DELETE", f"{base_url}/tasks/{task_id}")
        assert deleted.status_code == 204

        missing = call(session, "GET", f"{base_url}/tasks/{task_id}")
        assert missing.status_code == 404

    logger.info("request demo completed")


if __name__ == "__main__":
    main()
