"""Package only tracked MangaT sources and the locked CPU environment."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
HOST = "com.mangat.library"


def tracked_runtime_file(path):
    parts = path.parts
    if len(parts) < 2 or parts[0] != "runtime":
        return False
    return parts[1] in {"desktop_qt_ui", "manga_translator", "dict", "config", "presets",
                        "mangat_extension", "LICENSE.txt"} or path.as_posix() in {
        "runtime/doc/images/icon.png", "runtime/packaging/VERSION",
    }


def package_extension(runtime, output):
    extension = runtime / "mangat_extension"
    manifest_file = extension / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    manifest["icons"] = {}
    with Image.open(runtime / "doc/images/icon.png") as logo:
        for size in (16, 32, 48, 128):
            filename = f"icons/mangat-{size}.png"
            target = extension / filename
            target.parent.mkdir(exist_ok=True)
            source = logo.convert("RGBA")
            source.thumbnail((size, size), Image.Resampling.LANCZOS)
            icon = Image.new("RGBA", (size, size))
            icon.paste(source, ((size - source.width) // 2, (size - source.height) // 2))
            icon.save(target)
            manifest["icons"][str(size)] = filename
    manifest["action"]["default_icon"] = manifest["icons"]
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with zipfile.ZipFile(output / "MangaT-Chrome.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(extension.rglob("*")):
            if file.is_file():
                archive.write(file, Path("MangaT-Chrome") / file.relative_to(extension))
        archive.write(runtime / "LICENSE.txt", "MangaT-Chrome/LICENSE.txt")
    digest = hashlib.sha256(base64.b64decode(manifest["key"])).hexdigest()[:32]
    return digest.translate(str.maketrans("0123456789abcdef", "abcdefghijklmnop"))


def linux_package(bundle, output, version):
    package_root = bundle.parents[2]
    install = {
        SCRIPTS / "mangat": ("usr/bin/mangat", 0o755),
        SCRIPTS / "mangat-chrome-host": ("usr/lib/mangat/mangat-chrome-host", 0o755),
        SCRIPTS / "mangat_updater.py": ("usr/lib/mangat/mangat_updater.py", 0o644),
        SCRIPTS / "com.mangat.MangaT.desktop": ("usr/share/applications/com.mangat.MangaT.desktop", 0o644),
        bundle / "runtime/doc/images/icon.png": ("usr/share/pixmaps/com.mangat.MangaT.png", 0o644),
        bundle / "runtime/LICENSE.txt": ("usr/share/doc/mangat/copyright", 0o644),
    }
    for source, (dest, mode) in install.items():
        target = package_root / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        target.chmod(mode)
    manifest = package_root / "etc/opt/chrome/native-messaging-hosts" / f"{HOST}.json"
    manifest.parent.mkdir(parents=True)
    shutil.move(bundle / f"{HOST}.json", manifest)
    control = package_root / "DEBIAN"
    control.mkdir()
    (control / "control").write_text(
        "Package: mangat\n"
        f"Version: {version}\n"
        "Section: graphics\nPriority: optional\nArchitecture: amd64\n"
        "Maintainer: MangaT <TaiThanDen@users.noreply.github.com>\n"
        "Depends: libasound2t64, libegl1, libgl1, libglib2.0-0t64, libgtk-3-0t64, libnss3, "
        "libxkbcommon-x11-0, libxcb-cursor0, libxcb-icccm4, libxcb-keysyms1, libxcb-render-util0, "
        "libxcb-xinerama0, libxcb-xkb1, libxcb-util1, libxcomposite1, libxdamage1, libxrandr2, "
        "libxtst6, libxkbfile1, libfontconfig1, fonts-dejavu-core, python3, pkexec\n"
        "Homepage: https://github.com/TaiThanDen/MangaT\n"
        "Description: MangaT desktop reader and Chrome companion host\n",
        encoding="ascii",
    )
    subprocess.run(["dpkg-deb", "--root-owner-group", "-Zxz", "-z3", "--build",
                    package_root, output / "mangat_amd64.deb"], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--python-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        parser.error("--version must use digits in the form X.Y.Z")
    output = args.output.resolve()
    windows = sys.platform == "win32"
    bundle = output / ("bundle" if windows else "deb/usr/lib/mangat")
    runtime = bundle / "runtime"
    runtime.mkdir(parents=True)
    for entry in subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).split(b"\0"):
        path = Path(entry.decode())
        if tracked_runtime_file(path):
            source = ROOT / path
            if not source.is_file() or source.is_symlink():
                raise ValueError(f"Expected a tracked regular file: {path}")
            target = bundle / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    (runtime / "packaging/VERSION").write_text(args.version + "\n", encoding="ascii")
    shutil.copyfile(SCRIPTS / "entry.py", bundle / "mangat_entry.py")
    extension_id = package_extension(runtime, output)
    manifest = {
        "name": HOST,
        "description": "MangaT local library",
        "path": "MangaTChromeHost.exe" if windows else "/usr/lib/mangat/mangat-chrome-host",
        "type": "stdio",
        "allowed_origins": [f"chrome-extension://{extension_id}/"],
    }
    (bundle / f"{HOST}.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    python = bundle / "python"
    shutil.copytree(args.python_root, python, symlinks=not windows)
    site_dir = Path("Lib/site-packages" if windows else "lib/python3.12/site-packages")
    shutil.copytree(Path(sys.prefix) / site_dir, python / site_dir, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if not windows:
        linux_package(bundle, output, args.version)


if __name__ == "__main__":
    main()
