
import os
import json
import platform
import shutil
import subprocess

import psutil

from pathlib import Path
from datetime import datetime


GIB = 1024 ** 3


# Date and time

def get_current_datetime():

    now = datetime.now().astimezone()

    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "timezone": str(now.tzinfo),
        "utc_offset": now.strftime("%z"),
        "source": "Local operating system clock"
    }


# Operating system

def get_system_info():

    return {
        "operating_system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "architecture": platform.machine(),
        "python_version": platform.python_version()
    }


# CPU information

def get_cpu_info():

    frequency = psutil.cpu_freq()

    return {
        "processor": platform.processor(),
        "physical_cores": psutil.cpu_count(
            logical=False
        ),
        "logical_processors": os.cpu_count(),
        "architecture": platform.machine(),
        "frequency_mhz": (
            frequency.current
            if frequency else None
        )
    }


# CPU usage

def get_cpu_usage():

    usage = psutil.cpu_percent(
        interval=1,
        percpu=True
    )

    return {
        "total_percent": round(
            sum(usage) / len(usage), 2
        ),
        "per_core_percent": usage
    }


# RAM

def get_memory_info():

    memory = psutil.virtual_memory()

    return {
        "total_gib": round(memory.total / GIB, 2),
        "used_gib": round(memory.used / GIB, 2),
        "available_gib": round(
            memory.available / GIB, 2
        ),
        "usage_percent": memory.percent
    }


# Disk

def get_disk_info():

    drive = Path.home().anchor

    usage = shutil.disk_usage(drive)

    return {
        "drive": drive,
        "total_gib": round(usage.total / GIB, 2),
        "used_gib": round(usage.used / GIB, 2),
        "free_gib": round(usage.free / GIB, 2),
        "usage_percent": round(
            usage.used / usage.total * 100, 2
        )
    }


# Computer name

def get_computer_name():

    return {
        "computer_name": platform.node()
    }


# Running processes

def get_top_processes():

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "memory_info"]
    ):

        try:

            info = process.info

            if info["memory_info"] is None:
                continue

            processes.append({
                "pid": info["pid"],
                "name": info["name"],
                "memory_mib": round(
                    info["memory_info"].rss
                    / 1024 ** 2, 2
                )
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):

            continue

    processes.sort(
        key=lambda item: item["memory_mib"],
        reverse=True
    )

    return {
        "sorted_by": "memory_usage",
        "processes": processes[:10]
    }


# System uptime

def get_system_uptime():

    boot_time = psutil.boot_time()

    now = datetime.now().timestamp()

    seconds = max(0, int(now - boot_time))

    days, remainder = divmod(seconds, 86400)

    hours, remainder = divmod(remainder, 3600)

    minutes, seconds = divmod(remainder, 60)

    return {
        "days": days,
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds,
        "boot_time": datetime.fromtimestamp(
            boot_time
        ).isoformat()
    }


# Battery

def get_battery_info():

    battery = psutil.sensors_battery()

    if battery is None:

        return {
            "available": False
        }

    return {
        "available": True,
        "percent": battery.percent,
        "plugged_in": battery.power_plugged,
        "remaining_minutes": (
            round(battery.secsleft / 60)
            if battery.secsleft >= 0
            else None
        )
    }


# GPU information

def get_gpu_info():

    if platform.system() != "Windows":

        return {
            "error": "Currently supported on Windows only"
        }

    command = (
        "Get-CimInstance Win32_VideoController | "
        "Select-Object Name, DriverVersion, "
        "VideoProcessor | ConvertTo-Json -Compress"
    )

    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            command
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=True
    )

    if not result.stdout.strip():

        return {
            "gpus": []
        }

    data = json.loads(result.stdout)

    if isinstance(data, dict):

        data = [data]

    return {
        "gpus": data
    }
