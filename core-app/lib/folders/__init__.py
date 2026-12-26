import os
import pathlib
from lib.system import name


def get_data_folder():
    system_name = name()
    if system_name == "Windows":
        data_folder = pathlib.Path.home() / "AppData" / "Local" / "Programs Manager"
    elif system_name == "Linux":
        data_home = (
            os.environ.get("XDG_DATA_HOME")
            or pathlib.Path.home() / ".local" / "share"
        )
        data_folder = pathlib.Path(data_home) / "Programs Manager"
    else:
        raise OSError(f"Unsupported operating system: {system_name}")
    data_folder.mkdir(parents=True, exist_ok=True)
    return data_folder