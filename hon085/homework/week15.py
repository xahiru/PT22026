"""Start or stop only the five local Week 15 Docker applications."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import sleep
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
if os.name == 'nt' and not shutil.which('docker'):
    local = Path(os.environ['LOCALAPPDATA']) / 'Programs/DockerDesktop/resources/bin'
    os.environ['PATH'] = str(local) + os.pathsep + os.environ['PATH']


def docker(folder, *args):
    subprocess.run(['docker', *args], cwd=folder, check=True)


def single(folder, name, mapping, action):
    existing = subprocess.check_output(
        ['docker', 'container', 'ls', '-a', '--filter', 'name=^/' + name + '$',
         '--format', '{{.Names}}'], text=True
    ).splitlines()
    if name in existing:
        image = subprocess.check_output(['docker', 'inspect', '--format', '{{.Config.Image}}', name],
                                        text=True).strip()
        if image not in (name, name + ':latest'):
            raise SystemExit(f'{name} is already in use by another image.')
        docker(folder, action, name)
    elif action == 'start':
        docker(folder, 'build', '-t', name, '.')
        docker(folder, 'run', '-d', '--name', name, '-p', '127.0.0.1:' + mapping, name)


def launch(action):
    if not shutil.which('docker'):
        sys.exit('Docker CLI unavailable. Open Docker Desktop and check your PATH.')
    docker(ROOT, 'version', '--format', 'Docker Engine {{.Server.Version}}')
    for number in (1, 2, 3, 5, 6):
        folder = ROOT / (f'In Class Exercise/Exercise {number}' if number < 5 else f'Homework {number}')
        print(folder.name, flush=True)
        if number == 1:
            single(folder, 'hon085-portfolio', '8081:80', action)
        elif number == 5:
            single(folder, 'hon085-predictor', '8085:5000', action)
        elif action == 'stop':
            docker(folder, 'compose', 'stop')
        else:
            docker(folder, 'compose', 'up', '-d', '--build', '--wait')
            if number == 2:
                docker(folder, 'compose', 'exec', '-T', '-u', 'www-data',
                       'wordpress', 'php', '/opt/setup.php', 'install')
        if action == 'start':
            url = f'http://127.0.0.1:808{number}/'
            for _ in range(30):
                try:
                    with urlopen(url, timeout=4) as response:
                        print(response.status, url, flush=True)
                        break
                except OSError:
                    sleep(2)
            else:
                sys.exit('No response from ' + url + '. Check the logs in the project README.')
    docker(ROOT, 'ps', '--filter', 'name=hon085-', '--format', 'table {{.Names}}\t{{.Status}}\t{{.Ports}}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('start', 'stop'))
    try:
        launch(parser.parse_args().action)
    except subprocess.CalledProcessError as error:
        sys.exit(f'Docker command failed in the step above (code {error.returncode}).')
