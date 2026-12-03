
import os
from pathlib import Path

_dll_handle = None


def configure_ffmpeg():

    global _dll_handle

    if os.name != "nt":
        return

    if _dll_handle is not None:
        return

    packages = (
        Path(os.environ["LOCALAPPDATA"])
        / "Microsoft"
        / "WinGet"
        / "Packages"
    )

    for folder in packages.glob("Gyan.FFmpeg.Shared_*"):

        for dll in folder.rglob("avcodec-*.dll"):

            _dll_handle = os.add_dll_directory(str(dll.parent))

            print("FFmpeg Shared configurado correctamente.")

            return

    raise RuntimeError("No se encontraron las DLL de FFmpeg Shared.")
