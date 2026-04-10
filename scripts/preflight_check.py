import shutil
import subprocess
import sys


def run_command(command):
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except subprocess.TimeoutExpired as exc:
        class TimedOutResult:
            returncode = 1
            stdout = exc.stdout or ""
            stderr = exc.stderr or f"command timed out after {exc.timeout} seconds"

        return TimedOutResult()


def report(name, status, detail):
    print(f"[{status}] {name}: {detail}")


def check_docker():
    if not shutil.which("docker"):
        report("Docker", "FAIL", "docker executable not found")
        return False
    result = run_command(["docker", "version", "--format", "{{.Server.Version}}"])
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip() or "daemon unavailable"
        report("Docker", "WARN", detail)
        return False
    report("Docker", "PASS", f"server {result.stdout.strip()}")
    return True


def check_kubernetes():
    if not shutil.which("kubectl"):
        report("Kubernetes", "WARN", "kubectl executable not found")
        return False

    context = run_command(["kubectl", "config", "current-context"])
    if context.returncode != 0:
        detail = (context.stderr or context.stdout).strip() or "no active context"
        report("Kubernetes", "WARN", detail)
        return False

    auth = run_command(["kubectl", "auth", "can-i", "get", "pods"])
    if auth.returncode != 0:
        detail = (auth.stderr or auth.stdout).strip() or "cluster auth check failed"
        report("Kubernetes", "WARN", f"context {context.stdout.strip()} but auth check failed: {detail}")
        return False

    report("Kubernetes", "PASS", f"context {context.stdout.strip()} auth={auth.stdout.strip()}")
    return True


def check_playwright():
    try:
        import playwright  # noqa: F401
    except Exception as exc:
        report("Playwright", "WARN", f"package import failed: {exc}")
        return False

    probe = run_command(
        [
            sys.executable,
            "-c",
            (
                "from playwright.sync_api import sync_playwright;"
                "p=sync_playwright().start();"
                "b=p.chromium.launch();"
                "b.close();"
                "p.stop()"
            ),
        ]
    )
    if probe.returncode != 0:
        raw_detail = (probe.stderr or probe.stdout).strip() or "browser launch failed"
        detail = raw_detail.splitlines()[-1]
        report("Playwright", "WARN", detail)
        return False

    report("Playwright", "PASS", "chromium launch succeeded")
    return True


def main():
    print("Enterprise Test Platform preflight")
    checks = [
        check_docker(),
        check_kubernetes(),
        check_playwright(),
    ]
    if all(checks):
        print("Preflight complete: environment is ready.")
        return 0

    print("Preflight complete: some checks need attention before full validation/deployment.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
