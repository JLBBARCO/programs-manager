import json
from pathlib import Path
from lib.log import warning
from lib.system import name


def read_json(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = f.read().strip()
        dictionary = json.loads(data) if data else {}
        return dictionary


def read_internal_json(file, subfolder=None):
    file_path = Path(__file__).resolve().parents[2] / 'systems' / name().lower() / 'json' / (subfolder or '') / f'{file}.json'
    if not file_path.exists():
        warning(f'File {file}.json not found, creating default file.')
        write_json()
    return read_json(file_path)


def read_system_json(file, subfolder=None):
    folder = Path(__file__).resolve().parents[2] / 'systems' / name().lower() / 'json'
    if subfolder:
        folder = folder / subfolder
    return read_json(folder / f'{file}.json')


def write_json(data=None):
    from lib.folders import get_data_folder

    default_description = "User data generated after execution of write system"
    if isinstance(data, dict) and 'data' in data:
        payload = {
            "name": str(data.get('name', 'User')).strip() or 'User',
            "description": str(data.get('description', default_description)).strip() or default_description,
            "data": data.get('data', []),
        }
    else:
        payload = {
            "name": "User",
            "description": default_description,
            "data": [] if data is None else data,
        }

    folder = get_data_folder()
    with open(f'{folder}/user.json', 'w', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
