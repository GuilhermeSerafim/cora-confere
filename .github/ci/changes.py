"""Select checks from git diff --no-renames --name-only -z on stdin."""
import sys


paths = [p for p in sys.stdin.buffer.read().split(b"\0") if p]
pipeline = any(p.startswith(b".github/") for p in paths)
package = pipeline or any(p.startswith(b"packaging/") or p == b"pyproject.toml" for p in paths)
demo = package or any(p.startswith((b"paxpro_demo/", b"tests/")) for p in paths)
landing = pipeline or any(p.startswith(b"landing/") for p in paths)
for name, enabled in [("demo", demo), ("landing", landing), ("package", package)]:
    print(f"{name}={str(enabled).lower()}")
