"""Check a delivery identifier against pyproject.toml in the checked-out project."""
import argparse
import tomllib


parser = argparse.ArgumentParser(description=__doc__)
group = parser.add_mutually_exclusive_group(required=True)
group.add_argument("--tag")
group.add_argument("--file-version")
args = parser.parse_args()

with open("pyproject.toml", "rb") as project:
    version = tomllib.load(project)["project"]["version"]

if args.tag is not None:
    actual, expected = args.tag, f"v{version}"
else:
    actual, expected = args.file_version, version
if actual != expected:
    parser.exit(1, f"Version mismatch: expected {expected!r}, received {actual!r}.\n")
