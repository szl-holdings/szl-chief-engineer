"""Verify a Space mirror from committed bytes, independent of checkout filters."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "SZLHOLDINGS/szl-chief-engineer"
README_PROJECTION_SCHEMA = "private-source-link/v1"
PRIVATE_REFERENCE = re.compile(
    rb"`([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/tree/[A-Za-z0-9_./-]+)` "
    rb"\(private repository; link removed\)"
)
EXTRAS = {".github/workflows/source-parity.yml",
          "CITATION.cff",
          "LICENSE",
          "SECURITY.md",
          "SPACE_LOCK.json",
          "WIRE.md",
          "WIRE_MANIFEST.json",
          "scripts/python_version_contract.py",
          "scripts/repo_hygiene_check.py",
          "scripts/test_python_version_contract.py",
          "scripts/test_repo_hygiene_check.py",
          "tools/check_mirror.py",
          "tools/test_check_mirror.py"}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], timeout=30)


def snapshot():
    files = {}
    for item in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not item:
            continue
        meta, raw = item.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = raw.decode("utf-8")
        if mode not in {"100644", "100755"} or kind != "blob":
            raise ValueError("unexpected entry: " + path)
        if path not in EXTRAS and not path.startswith(".github/"):
            files[path] = git("cat-file", "blob", oid)
    return files


def check(lock, files):
    if (lock.get("source") != SOURCE or lock.get("schema") != "space-lock/v1"
            or not re.fullmatch("[0-9a-f]{40}", lock.get("revision", ""))
            or lock["revision"] == "0" * 40):
        raise ValueError("missing or invalid source identity")
    if not files or files.keys() != lock["files"].keys():
        raise ValueError("mirror path set differs from lock")
    projection = lock.get("readme_projection")
    if projection is not None:
        if (not isinstance(projection, dict)
                or set(projection) != {"schema", "occurrences", "rendered_sha256"}
                or projection["schema"] != README_PROJECTION_SCHEMA
                or type(projection["occurrences"]) is not int
                or projection["occurrences"] != 1
                or not isinstance(projection["rendered_sha256"], str)
                or not re.fullmatch("[0-9a-f]{64}", projection["rendered_sha256"])):
            raise ValueError("invalid README projection")
    for path, data in files.items():
        if data.strip() == b"[object Object]" or not data.strip():
            raise ValueError("empty or serialized object: " + path)
        if path == "README.md" and projection is not None:
            # Reconstruct only the reviewed rendering change. The lock remains
            # the digest of the original pinned Hub bytes, not local prose.
            matches = list(PRIVATE_REFERENCE.finditer(data))
            if len(matches) != 1:
                raise ValueError("README projection must occur exactly once")
            if hashlib.sha256(data).hexdigest() != projection["rendered_sha256"]:
                raise ValueError("rendered README content mismatch")
            match = matches[0]
            original = b"<https://github.com/" + match.group(1) + b">"
            if original in data:
                raise ValueError("original private link remains in README")
            data = data[:match.start()] + original + data[match.end():]
        if lock["files"][path] != {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}:
            raise ValueError("content mismatch: " + path)
        if path.endswith(".py"):
            compile(data, path, "exec")
        if path.endswith(".json"):
            json.loads(data)


if __name__ == "__main__":
    metadata = json.loads(git("show", "HEAD:SPACE_LOCK.json"))
    check(metadata, snapshot())
    print(SOURCE, metadata["revision"], len(metadata["files"]), "locked files verified")
