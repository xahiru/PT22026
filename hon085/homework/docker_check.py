"""Show real Docker CLI output and host HTTP checks. Optionally capture a report with Edge."""
from datetime import datetime
from html import escape, unescape
from urllib.request import urlopen
import argparse
import subprocess
from week15 import ROOT

APPS = {
    1: ('Portfolio', 'portfolio', 1),
    2: ('Off Campus', 'journal', 2),
    3: ('Rollbook', 'students', 2),
    5: ('Studyline', 'predictor', 1),
    6: ('Daymark', 'tasks', 3),
}


def docker(*args):
    return subprocess.check_output(['docker', *args], encoding='utf8', timeout=30).strip()


def check(number):
    title, prefix, count = APPS[number]
    folder = ROOT / (f'In Class Exercise/Exercise {number}' if number < 5 else f'Homework {number}')
    name = 'hon085-' + prefix
    url = f'http://127.0.0.1:808{number}/'
    listing = docker('ps', '--filter', 'name=' + name, '--format',
                     'table {{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}')
    names = docker('ps', '--filter', 'name=' + name, '--format', '{{.Names}}').splitlines()
    if len(names) != count:
        raise RuntimeError(f'Expected {count} running containers for {title}. Found {names}.')
    fmt = '{{.Name}}  {{.State.Status}}  {{.State.Health.Status}}'
    state = docker('inspect', '--format', fmt, *names)
    if not all(line.endswith('running  healthy') for line in state.splitlines()):
        raise RuntimeError(state)
    with urlopen(url, timeout=20) as response:
        html = response.read().decode()
        page_title = html.split('<title>', 1)[1].split('</title>', 1)[0]
        result = f'HTTP {response.status} {response.reason}    {unescape(page_title)}'
    sections = [
        ('docker ps --filter name=' + name + '    (selected columns)', listing),
        ('docker inspect    (container name, state and health)', state),
        ('GET ' + url, result)
    ]
    if number == 2:
        cli = ['exec', '-u', 'www-data', 'hon085-journal-wordpress-1', 'php', '/opt/setup.php', 'check']
        sections.append(('docker ' + ' '.join(cli), docker(*cli)))
    if number == 6:
        with urlopen(url + 'api/health', timeout=10) as response:
            sections.append(('GET ' + url + 'api/health', response.read().decode().strip()))
    print(title)
    for label, output in sections:
        print(label, output, sep='\n')
    if not page:
        return
    timestamp = datetime.now().astimezone().strftime('%d %b %Y   %H:%M:%S  %z')
    blocks = ''.join(f'<section><h2>{escape(label)}</h2><pre>{escape(output)}</pre></section>'
                     for label, output in sections)
    page.set_content(f'''<!doctype html><html lang="en"><meta charset="utf-8">
    <style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f1f4f7;color:#142b3d;padding:42px;font:18px "Segoe UI",sans-serif}}
    header{{display:flex;justify-content:space-between;align-items:center}}
    h1{{font-size:34px;letter-spacing:-1px;margin:0 0 4px}}p{{margin:0;color:#536774}}
    h2,pre{{font:18px/1.55 Consolas,monospace;margin:0;white-space:pre-wrap;overflow-wrap:anywhere}}
    section{{margin-top:24px;border-radius:10px;overflow:hidden;background:#112739}}
    h2{{background:#1c394d;color:#96efd9;padding:12px 24px}}
    pre{{color:#fff;padding:19px 24px}}
    </style><header><div><h1>{escape(title)} / Docker checks</h1>
    <p>hon085 &nbsp; · &nbsp; Docker CLI output and host requests</p></div>
    <p>{timestamp}</p></header>{blocks}</html>''')
    target = folder / 'screenshots'
    target.mkdir(exist_ok=True)
    page.screenshot(path=str(target / 'containers.png'), full_page=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true', help='Requires Playwright and Microsoft Edge')
    page = None
    if parser.parse_args().capture:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as runner:
            browser = runner.chromium.launch(channel='msedge')
            page = browser.new_page(viewport={'width': 1480, 'height': 480})
            for number in APPS:
                check(number)
            browser.close()
    else:
        for number in APPS:
            check(number)
