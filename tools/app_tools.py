
import os
import subprocess

from pathlib import Path

import psutil

from tools.file_write_tools import WORKSPACE


WINDOWS = Path(
    os.environ.get("SystemRoot", r"C:\Windows")
)

PROGRAM_FILES = Path(
    os.environ.get("ProgramFiles", r"C:\Program Files")
)

PROGRAM_FILES_X86 = Path(
    os.environ.get(
        "ProgramFiles(x86)",
        r"C:\Program Files (x86)"
    )
)

LOCAL_APP_DATA = Path(
    os.environ["LOCALAPPDATA"]
)


# Authorized applications

APPLICATIONS = {

    "notepad": {
        "name": "Notepad",
        "processes": ["notepad.exe"],
        "paths": [
            WINDOWS / "System32" / "notepad.exe"
        ]
    },

    "calculator": {
        "name": "Calculator",
        "processes": [
            "calculatorapp.exe",
            "calculator.exe",
            "calc.exe"
        ],
        "paths": [
            WINDOWS / "System32" / "calc.exe"
        ]
    },

    "explorer": {
        "name": "File Explorer",
        "processes": ["explorer.exe"],
        "paths": [
            WINDOWS / "explorer.exe"
        ]
    },

    "firefox": {
        "name": "Mozilla Firefox",
        "processes": ["firefox.exe"],
        "paths": [
            PROGRAM_FILES / "Mozilla Firefox" / "firefox.exe",
            PROGRAM_FILES_X86 / "Mozilla Firefox" / "firefox.exe"
        ]
    },

    "chrome": {
        "name": "Google Chrome",
        "processes": ["chrome.exe"],
        "paths": [
            PROGRAM_FILES / "Google/Chrome/Application/chrome.exe",
            PROGRAM_FILES_X86 / "Google/Chrome/Application/chrome.exe",
            LOCAL_APP_DATA / "Google/Chrome/Application/chrome.exe"
        ]
    },

    "edge": {
        "name": "Microsoft Edge",
        "processes": ["msedge.exe"],
        "paths": [
            PROGRAM_FILES_X86 / "Microsoft/Edge/Application/msedge.exe",
            PROGRAM_FILES / "Microsoft/Edge/Application/msedge.exe"
        ]
    },

    "vscode": {
        "name": "Visual Studio Code",
        "processes": ["code.exe"],
        "paths": [
            LOCAL_APP_DATA / "Programs/Microsoft VS Code/Code.exe",
            PROGRAM_FILES / "Microsoft VS Code/Code.exe"
        ]
    },

    "ollama": {
        "name": "Ollama",
        "processes": [
            "ollama.exe",
            "ollama app.exe"
        ],
        "paths": [
            LOCAL_APP_DATA / "Programs/Ollama/ollama app.exe"
        ]
    }

}


# Find installed executable

def find_executable(app):

    for path in app["paths"]:

        if path.is_file():

            return path

    return None


# List authorized applications

def list_available_apps():

    applications = []

    for app_id, app in APPLICATIONS.items():

        executable = find_executable(app)

        applications.append({
            "id": app_id,
            "name": app["name"],
            "available": executable is not None
        })

    return {
        "applications": applications
    }


# Application status

def get_app_status(app_name):

    app_name = app_name.strip().lower()

    if app_name not in APPLICATIONS:

        return {
            "error": "Application not authorized"
        }

    app = APPLICATIONS[app_name]

    matches = []

    for process in psutil.process_iter(
        ["pid", "name"]
    ):

        try:

            name = (
                process.info["name"] or ""
            ).lower()

            if name in app["processes"]:

                matches.append({
                    "pid": process.info["pid"],
                    "name": name
                })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):

            continue

    return {
        "application": app["name"],
        "running": bool(matches),
        "process_count": len(matches),
        "processes": matches[:20]
    }


# Launch authorized application

def open_application(app_name):

    app_name = app_name.strip().lower()

    if app_name not in APPLICATIONS:

        return {
            "error": "Application not authorized"
        }

    app = APPLICATIONS[app_name]

    executable = find_executable(app)

    if executable is None:

        return {
            "error": "Application not found",
            "application": app["name"]
        }

    process = subprocess.Popen(
        [str(executable)],
        shell=False,
        cwd=str(executable.parent)
    )

    return {
        "success": True,
        "action": "launch_requested",
        "application": app["name"],
        "pid": process.pid
    }


# Open ESCOTI workspace

def open_workspace():

    if not WORKSPACE.is_dir():

        return {
            "error": "Workspace not found"
        }

    if (
        WORKSPACE.is_symlink()
        or WORKSPACE.is_junction()
    ):

        return {
            "error": "Invalid workspace"
        }

    explorer = WINDOWS / "explorer.exe"

    subprocess.Popen(
        [
            str(explorer),
            str(WORKSPACE.resolve())
        ],
        shell=False
    )

    return {
        "success": True,
        "action": "workspace_launch_requested",
        "path": str(WORKSPACE)
    }
