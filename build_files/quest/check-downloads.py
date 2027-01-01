#!/usr/bin/env python3
"""Report every pinned download that is gone, before the long build stages."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import time
import urllib.error
import urllib.request

GONE = (404, 410)


def specs(node, name=""):
    if "url" in node:
        yield name.strip("/"), [node["url"], *node.get("mirrors", [])]
        return
    for key, value in node.items():
        if isinstance(value, dict):
            yield from specs(value, name + "/" + key)


def status(url, attempts=3):
    """Return whether the server has the file, or None if it did not answer clearly."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20):
                return True
        except urllib.error.HTTPError as error:
            if error.code in GONE:
                return False
        except OSError:
            pass
        if attempt + 1 < attempts:
            time.sleep(2)
    return None


def main():
    wanted = list(specs(json.loads(Path(__file__).with_name("dependencies.json").read_text())))
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda item: [status(url) for url in item[1]], wanted))
    missing = [item for item, found in zip(wanted, results) if all(value is False for value in found)]
    for (name, urls), found in zip(wanted, results):
        if not any(found) and (name, urls) not in missing:
            # Leave temporary outages to the build's own download step.
            print(f"Could not confirm {name}: {urls[0]}")
    for name, urls in missing:
        print(f"::error::{name} is no longer available: {urls[0]}")
    print(f"Checked {len(wanted)} pinned downloads; {len(missing)} missing.")
    raise SystemExit(bool(missing))


if __name__ == "__main__":
    main()
