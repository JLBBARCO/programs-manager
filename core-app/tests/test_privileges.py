import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib import privileges


class EnsureElevatedTests(unittest.TestCase):
    def test_windows_relaunch_quotes_script_and_arguments(self):
        shell32 = Mock()
        shell32.IsUserAnAdmin.return_value = 0
        shell32.ShellExecuteW.return_value = 33
        windll = Mock(shell32=shell32)

        with (
            patch.object(privileges.os, "name", "nt"),
            patch.object(privileges.ctypes, "windll", windll, create=True),
            patch.object(privileges.sys, "executable", r"C:\Python 3\python.exe"),
            patch.object(
                privileges.sys,
                "argv",
                [r"C:\My App\main.py", "--option", "a value"],
            ),
            patch.object(privileges.sys, "frozen", False, create=True),
            patch.object(privileges.os, "getcwd", return_value=r"C:\My App"),
            patch.object(privileges.Path, "resolve", return_value=Path(r"C:\My App\main.py")),
        ):
            with self.assertRaises(SystemExit) as raised:
                privileges.ensure_elevated()

        self.assertEqual(raised.exception.code, 0)
        call = shell32.ShellExecuteW.call_args.args
        self.assertEqual(call[1:3], ("runas", r"C:\Python 3\python.exe"))
        self.assertEqual(
            call[3],
            '"C:\\My App\\main.py" --option "a value"',
        )
        self.assertEqual(call[4], r"C:\My App")

    def test_windows_reports_cancelled_elevation(self):
        shell32 = Mock()
        shell32.IsUserAnAdmin.return_value = 0
        shell32.ShellExecuteW.return_value = 5

        with (
            patch.object(privileges.os, "name", "nt"),
            patch.object(
                privileges.ctypes,
                "windll",
                Mock(shell32=shell32),
                create=True,
            ),
        ):
            with self.assertRaisesRegex(OSError, "elevation was cancelled"):
                privileges.ensure_elevated()

    def test_linux_reexecutes_through_sudo(self):
        with (
            patch.object(privileges.os, "name", "posix"),
            patch.object(privileges.os, "geteuid", return_value=1000, create=True),
            patch.object(privileges.sys, "executable", "/usr/bin/python3"),
            patch.object(privileges.sys, "argv", ["main.py", "a value"]),
            patch.object(privileges.os, "execvp", side_effect=OSError("sudo missing")) as execvp,
        ):
            with self.assertRaisesRegex(RuntimeError, "sudo missing"):
                privileges.ensure_elevated()

        execvp.assert_called_once_with(
            "sudo", ["sudo", "/usr/bin/python3", "main.py", "a value"]
        )

    def test_root_does_not_relaunch(self):
        with (
            patch.object(privileges.os, "name", "posix"),
            patch.object(privileges.os, "geteuid", return_value=0, create=True),
            patch.object(privileges.os, "execvp") as execvp,
        ):
            privileges.ensure_elevated()

        execvp.assert_not_called()


if __name__ == "__main__":
    unittest.main()
