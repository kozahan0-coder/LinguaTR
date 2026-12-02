"""Bind the candidate files to a single checkout, rejecting partial or modified sets."""
import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from zipfile import ZipFile

FILES = (
    "LinguaTR_9.0_Ubuntu_amd64.deb",
    "LinguaTR_9.0_Windows_Setup.exe",
    "LinguaTR_9.0_Tam_Kaynak.zip",
    "SOURCE_SHA",
)
SUMS = "SHA256SUMS"


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def file_digest(path):
    if not path.is_file() or path.is_symlink() or not path.stat().st_size:
        raise ValueError(f"Missing, empty or non-regular file: {path}")
    with path.open("rb") as stream:
        return digest(stream)


def check_sha(sha):
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Expected a full Git commit SHA")


def listing(directory):
    return {p.name for p in directory.iterdir()}


def create(directory, sha):
    check_sha(sha)
    if listing(directory) != set(FILES[:-1]):
        raise ValueError("Unexpected or missing candidate output")
    for name in FILES[:-1]:
        file_digest(directory / name)
    (directory / "SOURCE_SHA").write_bytes((sha + "\n").encode("ascii"))
    (directory / SUMS).write_bytes(
        "".join(f"{file_digest(directory / name)}  {name}\n" for name in FILES).encode("ascii")
    )


def verify(directory, sha):
    check_sha(sha)
    if listing(directory) != set(FILES) | {SUMS}:
        raise ValueError("Unexpected or missing candidate file")
    if (directory / SUMS).is_symlink() or (directory / "SOURCE_SHA").is_symlink():
        raise ValueError("Manifest must contain regular files")
    if (directory / "SOURCE_SHA").read_bytes() != (sha + "\n").encode("ascii"):
        raise ValueError("Candidate source SHA mismatch")
    expected = "".join(f"{file_digest(directory / name)}  {name}\n" for name in FILES).encode("ascii")
    if (directory / SUMS).read_bytes() != expected:
        raise ValueError("Candidate SHA256SUMS mismatch")
    print(f"Verified all candidate assets for {sha}")


def verify_source(archive, root):
    """Verify every tracked file and executable bit in a clean checkout's ZIP."""
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8").split("\0")
    names = set(filter(None, tracked))
    with ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) != len(names) or {e.filename for e in entries} != names:
            raise ValueError("Source ZIP differs from tracked file set")
        for entry in entries:
            path = root / entry.filename
            if path.is_symlink():
                raise ValueError(f"Unsupported symlink: {entry.filename}")
            with z.open(entry) as stream, path.open("rb") as original:
                if digest(stream) != digest(original):
                    raise ValueError(f"Source ZIP content mismatch: {entry.filename}")
            if (entry.external_attr >> 16) & 0o111 != path.stat().st_mode & 0o111:
                raise ValueError(f"Source ZIP mode mismatch: {entry.filename}")
    print(f"Verified {len(names)} tracked source files")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    for action in ("create", "verify"):
        s = sub.add_parser(action)
        s.add_argument("directory", type=Path)
        s.add_argument("sha")
    s = sub.add_parser("source")
    s.add_argument("archive", type=Path)
    args = p.parse_args()
    if args.command == "source":
        verify_source(args.archive, Path(__file__).resolve().parents[1])
    else:
        globals()[args.command](args.directory, args.sha)


if __name__ == "__main__":
    main()
