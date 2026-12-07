
import os
import fnmatch
import time

from pathlib import Path
from datetime import datetime

import psutil

from core.config import BASE_DIR


HOME = Path.home()

ALLOWED_ROOTS = [
    HOME / "Desktop",
    HOME / "Documents",
    HOME / "Downloads",
    HOME / "EscotiWorkspace",
    BASE_DIR
]

MAX_RESULTS = 50
MAX_READ_BYTES = 64 * 1024
MAX_SEARCH_SECONDS = 5
MAX_SEARCH_ENTRIES = 10000

BLOCKED_NAMES = {
    ".env",
    ".git",
    ".venv",
    ".ssh",
    ".aws",
    ".gnupg",
    ".ollama",
    "credentials",
    "credentials.json",
    "secrets.json",
    "secrets.toml",
    "id_rsa",
    "id_ed25519"
}

BLOCKED_EXTENSIONS = {
    ".pem",
    ".key",
    ".pfx",
    ".p12",
    ".kdbx"
}

TEXT_EXTENSIONS = {
    ".txt",
    ".md",
    ".py",
    ".json",
    ".csv",
    ".html",
    ".css",
    ".js",
    ".ts",
    ".xml",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".log",
    ".ps1",
    ".bat",
    ".sh",
    ".sql",
    ".rs"
}


def is_blocked(path):

    for part in path.parts:

        name = part.lower()

        if (
            name in BLOCKED_NAMES
            or name.startswith(".env.")
        ):

            return True

    return path.suffix.lower() in BLOCKED_EXTENSIONS


def safe_path(value):

    raw = Path(value).expanduser()

    if ".." in raw.parts:

        raise PermissionError(
            "Parent directory traversal is not allowed"
        )

    if not raw.is_absolute():

        raise ValueError(
            "Use an absolute path or ~/..."
        )

    if is_blocked(raw):

        raise PermissionError(
            "Sensitive path blocked"
        )

    path = raw.resolve()

    if is_blocked(path):

        raise PermissionError(
            "Sensitive path blocked"
        )

    roots = [
        root.resolve()
        for root in ALLOWED_ROOTS
        if root.exists()
    ]

    if not any(
        path.is_relative_to(root)
        for root in roots
    ):

        raise PermissionError(
            "Path outside authorized directories"
        )

    return path


def safe_entry(path):

    try:

        if path.is_symlink() or path.is_junction():

            return False

        safe_path(str(path))

        return True

    except (OSError, ValueError, RuntimeError):

        return False


# Home directory

def get_home_directory():

    return {
        "home": str(HOME),
        "authorized_directories": [
            str(root)
            for root in ALLOWED_ROOTS
            if root.exists()
        ]
    }


# List directory

def list_directory(path):

    directory = safe_path(path)

    if not directory.is_dir():

        return {
            "error": "Directory not found"
        }

    entries = []
    truncated = False

    for item in directory.iterdir():

        if not safe_entry(item):
            continue

        if len(entries) >= MAX_RESULTS:

            truncated = True
            break

        entries.append({
            "name": item.name,
            "path": str(item),
            "type": (
                "directory"
                if item.is_dir()
                else "file"
            )
        })

    return {
        "directory": str(directory),
        "count": len(entries),
        "truncated": truncated,
        "entries": entries
    }


# Search files

def search_files(path, pattern):

    directory = safe_path(path)

    if not directory.is_dir():

        return {
            "error": "Directory not found"
        }

    if "/" in pattern or "\\" in pattern:

        return {
            "error": "Use a filename pattern only"
        }

    results = []
    examined = 0
    start = time.monotonic()
    limit_reached = False

    for root, dirs, files in os.walk(
        directory,
        followlinks=False
    ):

        if (
            time.monotonic() - start
            >= MAX_SEARCH_SECONDS
        ):

            limit_reached = True
            break

        dirs[:] = [
            name
            for name in dirs
            if safe_entry(Path(root) / name)
        ]

        examined += len(dirs)

        for name in files:

            examined += 1

            if (
                examined > MAX_SEARCH_ENTRIES
                or time.monotonic() - start
                >= MAX_SEARCH_SECONDS
            ):

                limit_reached = True
                break

            candidate = Path(root) / name

            if not safe_entry(candidate):
                continue

            if fnmatch.fnmatch(
                name.lower(),
                pattern.lower()
            ):

                results.append(str(candidate))

            if len(results) >= MAX_RESULTS:

                limit_reached = True
                break

        if limit_reached:
            break

    return {
        "directory": str(directory),
        "pattern": pattern,
        "matches": results,
        "count": len(results),
        "limit_reached": limit_reached
    }


# File metadata

def get_file_info(path):

    file = safe_path(path)

    if not file.is_file():

        return {
            "error": "File not found"
        }

    info = file.stat()

    return {
        "name": file.name,
        "path": str(file),
        "extension": file.suffix,
        "size_bytes": info.st_size,
        "size_mib": round(
            info.st_size / 1024 ** 2, 3
        ),
        "modified": datetime.fromtimestamp(
            info.st_mtime
        ).isoformat()
    }


# Read text or source code

def read_text_file(path):

    file = safe_path(path)

    if not file.is_file():

        return {
            "error": "File not found"
        }

    if file.suffix.lower() not in TEXT_EXTENSIONS:

        return {
            "error": "Unsupported text file format"
        }

    with file.open("rb") as handle:

        data = handle.read(MAX_READ_BYTES + 1)

    truncated = len(data) > MAX_READ_BYTES

    data = data[:MAX_READ_BYTES]

    if b"\x00" in data:

        return {
            "error": "Binary file not supported"
        }

    content = data.decode(
        "utf-8-sig",
        errors="replace"
    )

    return {
        "path": str(file),
        "content": content,
        "truncated": truncated,
        "bytes_read": len(data)
    }


# Available drives

def get_available_drives():

    drives = []

    for partition in psutil.disk_partitions(
        all=False
    ):

        drives.append({
            "device": partition.device,
            "mountpoint": partition.mountpoint,
            "filesystem": partition.fstype
        })

    return {
        "drives": drives
    }
