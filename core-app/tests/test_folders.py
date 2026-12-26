import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from lib import folders


class GetDataFolderTests(unittest.TestCase):
    def test_keeps_windows_data_folder(self):
        with TemporaryDirectory() as temporary_directory:
            home = Path(temporary_directory)
            with (
                patch.object(folders, 'name', return_value='Windows'),
                patch.object(Path, 'home', return_value=home),
            ):
                data_folder = folders.get_data_folder()

            self.assertEqual(data_folder, home / 'AppData' / 'Local' / 'Programs Manager')
            self.assertTrue(data_folder.is_dir())

    def test_uses_xdg_data_home_on_linux(self):
        with TemporaryDirectory() as temporary_directory:
            data_home = Path(temporary_directory) / 'xdg-data'
            with (
                patch.object(folders, 'name', return_value='Linux'),
                patch.dict(os.environ, {'XDG_DATA_HOME': str(data_home)}),
            ):
                data_folder = folders.get_data_folder()

            self.assertEqual(data_folder, data_home / 'Programs Manager')
            self.assertTrue(data_folder.is_dir())

    def test_defaults_to_local_share_when_xdg_data_home_is_unset(self):
        with TemporaryDirectory() as temporary_directory:
            home = Path(temporary_directory)
            with (
                patch.object(folders, 'name', return_value='Linux'),
                patch.object(Path, 'home', return_value=home),
                patch.dict(os.environ, {}, clear=True),
            ):
                data_folder = folders.get_data_folder()

            self.assertEqual(data_folder, home / '.local' / 'share' / 'Programs Manager')
            self.assertTrue(data_folder.is_dir())


if __name__ == '__main__':
    unittest.main()
