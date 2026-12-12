"""Run the authoring checks from this directory without copying code into the toolkit."""
import os
import subprocess
import sys
from workspace import SOURCE, configure


def run(name, *args):
    subprocess.run([sys.executable, str(SOURCE / name), *args], cwd=SOURCE, check=True)


if __name__ == '__main__':
    task = sys.argv[1:] or ['check']
    if task[0] not in ('check','retest','film','tour'):
        raise SystemExit('usage: python3 dev.py [check|retest|film|tour]')
    configure(view=task[0]=='film')
    if task[0]=='retest':
        run('build.py')
        run('verify.py','--run')
    elif task[0]=='check':
        run('verify.py')
    else:
        if task[0]=='film':
            run('film.py')
        run('tour.py')
