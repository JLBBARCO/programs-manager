import ctypes
import os
import subprocess
import sys
from pathlib import Path


def ensure_elevated() -> None:
    if os.name == "nt":
        _ensure_windows_admin()
    elif os.name == "posix":
        _ensure_posix_root()
    else:
        raise RuntimeError(f"Unsupported operating system: {os.name}")


def _ensure_windows_admin() -> None:
    if ctypes.windll.shell32.IsUserAnAdmin():
        return

    executable = sys.executable
    arguments = sys.argv[1:]
    if not getattr(sys, "frozen", False):
        arguments = [str(Path(sys.argv[0]).resolve()), *arguments]

    shell_execute = ctypes.windll.shell32.ShellExecuteW
    shell_execute.argtypes = (
        ctypes.c_void_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_wchar_p,
        ctypes.c_int,
    )
    shell_execute.restype = ctypes.c_void_p
    result = shell_execute(
        None,
        "runas",
        executable,
        subprocess.list2cmdline(arguments),
        os.getcwd(),
        1,
    )
    if result is None or result <= 32:
        raise OSError(
            result or 0,
            "Administrator elevation was cancelled or could not be started",
        )

    raise SystemExit(0)


def _ensure_posix_root() -> None:
    if os.geteuid() == 0:
        return

    try:
        os.execvp("sudo", ["sudo", sys.executable, *sys.argv])
    except OSError as error:
        raise RuntimeError(f"Could not restart with sudo: {error}") from error
