
import os
import re

from pathlib import Path


WORKSPACE = Path.home() / "EscotiWorkspace"

MAX_CONTENT_BYTES = 32 * 1024
MAX_FILE_BYTES = 256 * 1024

ALLOWED_EXTENSIONS = {
    ".txt",
    ".md",
    ".csv",
    ".json",
    ".py",
    ".html",
    ".css",
    ".js"
}


# Validate workspace paths

def safe_write_path(path):

    if not WORKSPACE.is_dir():

        raise PermissionError(
            "Workspace does not exist"
        )

    if (
        WORKSPACE.is_symlink()
        or WORKSPACE.is_junction()
    ):

        raise PermissionError(
            "Invalid workspace"
        )

    root = WORKSPACE.resolve()

    raw = Path(path).expanduser()

    if ".." in raw.parts:

        raise PermissionError(
            "Parent traversal is not allowed"
        )

    if not raw.is_absolute():

        if raw.anchor:

            raise PermissionError(
                "Invalid relative path"
            )

        raw = root / raw

    if not raw.is_relative_to(root):

        raise PermissionError(
            "Path outside workspace"
        )

    relative = raw.relative_to(root)

    if not relative.parts:

        raise PermissionError(
            "Workspace root cannot be modified"
        )

    current = root

    for part in relative.parts:

        if (
            part.startswith(".")
            or part.endswith((" ", "."))
            or os.path.isreserved(part)
            or re.search(r'[<>:"|?*]', part)
        ):

            raise PermissionError(
                "Invalid or restricted filename"
            )

        current = current / part

        if (
            current.is_symlink()
            or current.is_junction()
        ):

            raise PermissionError(
                "Filesystem links are not allowed"
            )

    target = raw.resolve()

    if not target.is_relative_to(root):

        raise PermissionError(
            "Path outside workspace"
        )

    return target


# Validate file extension

def validate_extension(path):

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:

        raise PermissionError(
            "Unsupported file extension"
        )


# Validate text content

def validate_content(content):

    data = content.encode("utf-8")

    if len(data) > MAX_CONTENT_BYTES:

        raise ValueError(
            "Content exceeds maximum allowed size"
        )

    return data


# Workspace information

def get_workspace_info():

    return {
        "workspace": str(WORKSPACE),
        "exists": WORKSPACE.is_dir(),
        "write_requires_confirmation": True
    }


# Create directory

def create_directory(path):

    directory = safe_write_path(path)

    directory.mkdir(
        parents=False,
        exist_ok=False
    )

    return {
        "success": True,
        "action": "directory_created",
        "path": str(directory)
    }


# Create a new file

def create_text_file(path, content):

    file = safe_write_path(path)

    validate_extension(file)

    data = validate_content(content)

    # Exclusive creation: never overwrite

    with file.open("xb") as handle:

        handle.write(data)

    return {
        "success": True,
        "action": "file_created",
        "path": str(file),
        "bytes_written": len(data)
    }


# Append content

def append_text_file(path, content):

    file = safe_write_path(path)

    validate_extension(file)

    data = validate_content(content)

    if not file.is_file():

        raise FileNotFoundError(
            "File does not exist"
        )

    info = file.stat()

    if info.st_nlink > 1:

        raise PermissionError(
            "Hard links are not allowed"
        )

    if info.st_size + len(data) > MAX_FILE_BYTES:

        raise ValueError(
            "Maximum file size exceeded"
        )

    with file.open("r+b") as handle:

        handle.seek(0, os.SEEK_END)

        handle.write(data)

    return {
        "success": True,
        "action": "content_appended",
        "path": str(file),
        "bytes_written": len(data)
    }


# Rename file

def rename_file(path, new_name):

    source = safe_write_path(path)

    if not source.is_file():

        raise FileNotFoundError(
            "File does not exist"
        )

    if Path(new_name).name != new_name:

        raise ValueError(
            "Provide a filename, not a path"
        )

    destination = safe_write_path(
        str(source.parent / new_name)
    )

    validate_extension(source)
    validate_extension(destination)

    if destination.exists():

        raise FileExistsError(
            "Destination already exists"
        )

    source.rename(destination)

    return {
        "success": True,
        "action": "file_renamed",
        "old_path": str(source),
        "new_path": str(destination)
    }
