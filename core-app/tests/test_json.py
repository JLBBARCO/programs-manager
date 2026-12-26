import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib import json as json_reader
from lib.screens import options as options_screen


class ReadSystemJsonTests(unittest.TestCase):
    def test_category_wrapper_is_normalized(self):
        json_file = {'file': 'games', 'system': ['Linux'], 'name': 'Gamer Tools'}
        with (
            patch.object(options_screen, 'name', return_value='Linux'),
            patch.object(
                options_screen,
                'read_system_json',
                return_value={'name': 'Games', 'data': [{'name': 'Steam'}]},
            ),
        ):
            self.assertEqual(
                options_screen.OptionsScreen._fetch_json_file(json_file),
                [{'name': 'Steam'}],
            )

    def test_category_json_files_are_readable(self):
        for system in ('linux', 'windows'):
            categories_folder = (
                Path(__file__).resolve().parents[1]
                / 'systems'
                / system
                / 'json'
                / 'categories'
            )
            if not categories_folder.is_dir():
                continue
            seen_ids = set()
            seen_names = set()
            for json_file in categories_folder.glob('*.json'):
                with self.subTest(system=system, file=json_file.name):
                    data = json_reader.read_json(json_file)
                    if isinstance(data, dict):
                        entries = data.get('data')
                        self.assertIsInstance(entries, list)
                    else:
                        entries = data
                        self.assertIsInstance(entries, list)
                    for entry in entries:
                        if not isinstance(entry, dict) or 'id' not in entry:
                            continue
                        with self.subTest(system=system, program=entry.get('name')):
                            self.assertNotIn(entry['id'], seen_ids)
                            self.assertNotIn(entry.get('name', '').casefold(), seen_names)
                            seen_ids.add(entry['id'])
                            seen_names.add(entry.get('name', '').casefold())

    def test_function_json_uses_config_subfolder(self):
        json_file = {
            'file': 'functions',
            'system': ['Linux'],
            'name': 'Functions',
            'subfolder': 'config',
        }
        with (
            patch.object(options_screen, 'name', return_value='Linux'),
            patch.object(
                options_screen,
                'read_system_json',
                return_value=[{'id': 'server-package'}],
            ) as read_system_json,
        ):
            self.assertEqual(
                options_screen.OptionsScreen._fetch_json_file(json_file),
                [{'id': 'server-package'}],
            )
            read_system_json.assert_called_once_with('functions', 'config')

    def test_reads_json_from_current_system_folder(self):
        with TemporaryDirectory() as temporary_directory:
            app_root = Path(temporary_directory) / 'core-app'
            for system in ('linux', 'windows'):
                json_folder = app_root / 'systems' / system / 'json' / 'categories'
                json_folder.mkdir(parents=True)
                (json_folder / 'internet.json').write_text(
                    f'[{{"id": "{system}"}}]',
                    encoding='utf-8',
                )
                config_folder = json_folder.parent / 'config'
                config_folder.mkdir()
                (config_folder / 'initialization-whitelist.json').write_text(
                    '["startup-app"]',
                    encoding='utf-8',
                )

            module_file = app_root / 'lib' / 'json' / '__init__.py'
            for system in ('Linux', 'Windows'):
                with (
                    self.subTest(system=system),
                    patch.object(json_reader, '__file__', str(module_file)),
                    patch.object(json_reader, 'name', return_value=system),
                ):
                    self.assertEqual(
                        json_reader.read_system_json('internet', 'categories'),
                        [{'id': system.lower()}],
                    )
                    self.assertEqual(
                        json_reader.read_system_json('initialization-whitelist', 'config'),
                        ['startup-app'],
                    )

    def test_raises_when_system_json_is_missing(self):
        with TemporaryDirectory() as temporary_directory:
            module_file = Path(temporary_directory) / 'core-app' / 'lib' / 'json' / '__init__.py'
            with (
                patch.object(json_reader, '__file__', str(module_file)),
                patch.object(json_reader, 'name', return_value='Windows'),
            ):
                with self.assertRaises(FileNotFoundError):
                    json_reader.read_system_json('missing', 'categories')


if __name__ == '__main__':
    unittest.main()
