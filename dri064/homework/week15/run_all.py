"""Build, run and check all the Week 15 exercises.

Start Docker Desktop first, then run:   python run_all.py
Run only some of them:                  python run_all.py exercise1 homework5
Run without stopping for screenshots:   python run_all.py --no-pause

For each exercise the script runs the Docker commands from the task list,
checks that the data survives a restart, and saves real screenshots of the
website in its screenshots folder. It pauses so that you can take a
screenshot of the terminal (Windows key + Shift + S).
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # ignore VPN proxies


def docker(folder, *args, check=True):
    """Show a Docker command and run it."""
    print(f"\n> docker {' '.join(args)}", flush=True)
    done = subprocess.run(["docker", *args], cwd=ROOT / folder)
    if check and done.returncode:
        raise RuntimeError(f"docker {' '.join(args)} failed")


def fetch(url, data=None, as_json=False):
    """GET a page, or POST data to it. Returns the text of the answer."""
    headers = {}
    if data is not None:
        if as_json:
            headers["Content-Type"] = "application/json"
            data = json.dumps(data)
        else:
            data = urllib.parse.urlencode(data)
        data = data.encode()
    with OPENER.open(urllib.request.Request(url, data, headers), timeout=15) as answer:
        return answer.read().decode()


def wait_for(url, text=""):
    """Wait up to three minutes for a page to work."""
    print(f"Waiting for {url}", flush=True)
    for _ in range(90):
        try:
            page = fetch(url)
            if text in page:
                return page
        except OSError:
            pass
        time.sleep(2)
    raise RuntimeError(f"{url} did not answer")


def check(ok, message):
    if not ok:
        raise RuntimeError("Check failed: " + message)
    print("OK:", message)


def find_browser():
    names = [
        r"Microsoft\Edge\Application\msedge.exe",
        r"Google\Chrome\Application\chrome.exe",
    ]
    for base in ("ProgramFiles(x86)", "ProgramFiles", "LocalAppData"):
        for name in names:
            path = Path(os.environ.get(base, "")) / name
            if path.is_file():
                return str(path)
    return shutil.which("google-chrome") or shutil.which("chromium")


def screenshot(folder, name, url):
    """Photograph a page with Edge or Chrome running in the background."""
    browser = find_browser()
    target = ROOT / folder / "screenshots" / f"{name}.png"
    target.parent.mkdir(exist_ok=True)
    target.unlink(missing_ok=True)
    if browser:
        profile = ROOT / ".browser-profile"
        subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-proxy-server",
             f"--user-data-dir={profile}", "--window-size=1200,1000",
             "--virtual-time-budget=5000", f"--screenshot={target}", url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90,
        )
        shutil.rmtree(profile, ignore_errors=True)
    if target.is_file():
        print(f"Saved {folder}/screenshots/{name}.png")
    else:
        print(f"Please take this screenshot yourself: {url}")


def pause(folder):
    print(f"\nTake a screenshot of this window now and save it in {folder}/screenshots.")
    input("Then press Enter to continue... ")


def exercise1():
    folder, url = "exercise1", "http://localhost:8080"
    docker(folder, "build", "-t", "portfolio", ".")
    docker(folder, "rm", "-f", "my-portfolio", check=False)
    docker(folder, "run", "-d", "--name", "my-portfolio", "-p", "8080:80", "portfolio")
    check("Driouach Wardiya" in wait_for(url), "the portfolio website works")
    docker(folder, "ps")
    docker(folder, "stop", "my-portfolio")
    docker(folder, "rm", "my-portfolio")
    docker(folder, "build", "-t", "portfolio", ".")
    docker(folder, "run", "-d", "--name", "my-portfolio", "-p", "8080:80", "portfolio")
    wait_for(url)
    screenshot(folder, "website", url)
    docker(folder, "ps")


def exercise2():
    folder, url = "exercise2", "http://localhost:8081"
    docker(folder, "compose", "up", "-d")
    docker(folder, "compose", "run", "--rm", "setup")
    wait_for(url, "Welcome to my WordPress website")
    check(True, "WordPress can read its pages from MySQL")
    # Remove the containers. The volumes keep the data.
    docker(folder, "compose", "down")
    docker(folder, "compose", "up", "-d")
    wait_for(url, "Welcome to my WordPress website")
    check(True, "the website is still there after the containers were removed")
    screenshot(folder, "home", url)
    for page in ("about", "services", "contact"):
        # ?pagename= works with every WordPress link setting
        screenshot(folder, page, f"{url}/?pagename={page}")
    docker(folder, "compose", "ps")


def exercise3():
    folder, url = "exercise3", "http://localhost:8082"
    docker(folder, "compose", "up", "-d", "--build")
    page = wait_for(url, "Registered students")
    # Sample people, not real students
    samples = [
        ("S2026001", "Sample Student One", "one@example.com", "Software Engineering"),
        ("S2026002", "Sample Student Two", "two@example.com", "Data Science"),
        ("S2026003", "Sample Student Three", "three@example.com", "Artificial Intelligence"),
    ]
    for number, name, email, major in samples:
        if number not in page:
            fetch(url + "/form.php", {"student_no": number, "full_name": name, "email": email, "major": major})
    page = fetch(url)
    check(all(s[0] in page for s in samples), "PHP saved three students in MySQL")
    docker(folder, "compose", "down")
    docker(folder, "compose", "up", "-d")
    page = wait_for(url, "Registered students")
    check(all(s[0] in page for s in samples), "the students are still there after a restart")
    screenshot(folder, "students", url)
    screenshot(folder, "add-student", url + "/form.php")
    docker(folder, "compose", "ps")


def homework5():
    folder, url = "homework5", "http://localhost:8083"
    docker(folder, "build", "-t", "student-prediction", ".")
    docker(folder, "rm", "-f", "student-prediction", check=False)
    docker(folder, "run", "-d", "--name", "student-prediction", "-p", "8083:5000", "student-prediction")
    wait_for(url + "/health")
    docker(folder, "stop", "student-prediction")
    docker(folder, "start", "student-prediction")
    wait_for(url + "/health")
    values = {"study_hours": 20, "attendance": 90, "previous_score": 75, "sleep_hours": 7.5}
    print("Sent:    ", values)
    answer = json.loads(fetch(url + "/predict", values, as_json=True))
    print("Received:", answer)
    check("predicted_score" in answer, "the prediction works after a restart")
    screenshot(folder, "prediction-page", url)
    docker(folder, "ps")
    docker(folder, "logs", "--tail", "15", "student-prediction")


def homework6():
    folder, url = "homework6", "http://localhost:8084"
    docker(folder, "compose", "up", "-d", "--build")
    print(wait_for(url + "/api/health", "connected").strip())
    samples = [
        {"title": "Write the Dockerfiles", "priority": "high", "status": "done"},
        {"title": "Take the screenshots", "priority": "medium", "status": "doing"},
        {"title": "Open the pull request", "priority": "high", "status": "todo"},
    ]
    titles = [task["title"] for task in json.loads(fetch(url + "/api/tasks"))]
    for task in samples:
        if task["title"] not in titles:
            fetch(url + "/api/tasks", task, as_json=True)
    before = json.loads(fetch(url + "/api/tasks"))
    check(len(before) >= 3, "the frontend, backend and database work together")
    docker(folder, "compose", "down")
    docker(folder, "compose", "up", "-d")
    wait_for(url + "/api/health", "connected")
    check(json.loads(fetch(url + "/api/tasks")) == before, "the tasks are still there after a restart")
    screenshot(folder, "tasks", url)
    docker(folder, "compose", "ps")
    docker(folder, "compose", "logs", "--tail", "5")


def main():
    steps = {f.__name__: f for f in (exercise1, exercise2, exercise3, homework5, homework6)}
    stop_for_screenshots = "--no-pause" not in sys.argv
    chosen = [name for name in sys.argv[1:] if name != "--no-pause"] or list(steps)
    unknown = [name for name in chosen if name not in steps]
    if unknown:
        sys.exit(f"Unknown: {', '.join(unknown)}. Choose from: {', '.join(steps)}")
    if not shutil.which("docker") or subprocess.run(["docker", "info"], capture_output=True).returncode:
        sys.exit("Docker is not running. Start Docker Desktop, wait until it is ready, and try again.")

    failed = []
    for name in chosen:
        print(f"\n{'=' * 60}\n{name}\n{'=' * 60}")
        try:
            steps[name]()
            if stop_for_screenshots:
                pause(name)
        except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"\nPROBLEM in {name}: {error}")
            failed.append(name)
    print("\nFinished. " + (f"Problems in: {', '.join(failed)}" if failed else "Everything works."))


if __name__ == "__main__":
    main()
