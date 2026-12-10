import shutil
import subprocess

from lib.log import error
from lib.system import name
from lib.execution import run


def update_programs():
    if name() == 'Windows':
        if not shutil.which('winget'):
            error('Could not update programs: winget is not available.')
            return
        run(
            ['winget', 'upgrade', '--all', '--accept-source-agreements', '--accept-package-agreements'],
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
    elif name() == 'Linux':
        if not shutil.which('apt'):
            error('Could not update programs: apt is not available.')
            return
        run(
            ['sudo', 'apt', 'upgrade', '-y'],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )