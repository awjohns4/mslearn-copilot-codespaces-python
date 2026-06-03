#!/usr/bin/env python3

"""Ping a /health endpoint and print the result."""

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ping a health endpoint.")
    parser.add_argument(
        "--url",
        default="http://localhost:8000/health",
        help="Health endpoint URL to check (default: %(default)s)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="Request timeout in seconds (default: %(default)s)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    request = Request(args.url, method="GET")

    try:
        with urlopen(request, timeout=args.timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            print(f"Health check succeeded: {response.status}")
            if body:
                try:
                    print(json.dumps(json.loads(body), indent=2))
                except json.JSONDecodeError:
                    print(body)
            return 0
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        print(f"Health check failed: {error.code}")
        if body:
            print(body)
        return 1
    except URLError as error:
        print(f"Health check failed: {error.reason}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
