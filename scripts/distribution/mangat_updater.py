"""Install the verified Ubuntu package after the desktop process exits."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time


def install_deb(download, digest, version):
    if os.geteuid() != 0 or not re.fullmatch(r"[a-f0-9]{64}", digest):
        return 1
    with tempfile.TemporaryDirectory(prefix="mangat-apt-") as directory:
        # APT only receives a root-owned copy whose contents were verified as root.
        target = Path(directory) / "mangat_amd64.deb"
        shutil.copyfile(download, target)
        with target.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != digest:
                return 1
        fields = subprocess.check_output(
            ["/usr/bin/dpkg-deb", "--field", target, "Package", "Version", "Architecture"], text=True,
        ).splitlines()
        if set(fields) != {"Package: mangat", f"Version: {version}", "Architecture: amd64"}:
            return 1
        Path(directory).chmod(0o755)
        return subprocess.run(
            ["/usr/bin/apt-get", "--assume-yes", "--no-remove", "install", target],
            env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"}, check=False,
        ).returncode


def wait_for_exit(pid):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.2)
    return False


def update(launcher, download, digest, version, pid):
    download = Path(download)
    directory = download.parent
    try:
        if not wait_for_exit(int(pid)) or (directory / "ready").read_bytes() != b"1":
            return 1
        try:
            result = subprocess.run(
                ["/usr/bin/pkexec", "--disable-internal-agent", "/usr/bin/python3", "-I",
                 str(Path(__file__).resolve()), "--install-deb", str(download), digest, version],
                check=False, cwd="/",
            ).returncode
        except OSError:
            result = 1
        env = {**os.environ, "MANGAT_UPDATE_RESULT": str(result)}
        subprocess.Popen([launcher], cwd=Path.home(), env=env, start_new_session=True)
        return result
    finally:
        shutil.rmtree(directory, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1] == "--install-deb":
        raise SystemExit(install_deb(*sys.argv[2:]))
    raise SystemExit(update(*sys.argv[1:]))
