import json
import subprocess
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

ROOT = Path(__file__).resolve().parent


def get_app_url():
    result = subprocess.run(
        ["docker", "compose", "config", "--format", "json"],
        cwd=ROOT,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    config = json.loads(result.stdout)

    for service in config["services"].values():
        for port in service.get("ports", []):
            if isinstance(port, dict) and int(port.get("target", 0)) == 80:
                published = port.get("published")
                if published:
                    return f"http://127.0.0.1:{published}"

    raise RuntimeError(
        "Frontend port 80 is not published in Docker Compose."
    )


def main():
    print("Starting CourseHub...")

    url = get_app_url()

    result = subprocess.run(
        ["docker", "compose", "up", "-d", "--build"],
        cwd=ROOT
    )

    if result.returncode != 0:
        raise RuntimeError("Docker startup failed.")

    print("Waiting for application health...")

    for attempt in range(60):
        try:
            with urlopen(url + "/health", timeout=3) as response:
                data = json.loads(response.read())

                if response.status == 200 and data.get("status") == "healthy":
                    print("CourseHub is ready!")
                    print("Opening browser:", url)
                    webbrowser.open_new_tab(url)
                    return

        except (URLError, OSError, TimeoutError, ValueError):
            pass

        time.sleep(2)

    subprocess.run(["docker", "compose", "ps"], cwd=ROOT)
    subprocess.run(
        ["docker", "compose", "logs", "--tail", "40"],
        cwd=ROOT
    )
    raise RuntimeError("Application did not become healthy.")


if __name__ == "__main__":
    main()
