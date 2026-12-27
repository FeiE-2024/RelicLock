"""Build GitHub Release assets for RelicLock.

Creates:
  release/RelicLock-v<version>-win-x64.exe
  release/RelicLock-v<version>-win-x64.zip
  release/SHA256SUMS.txt
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from reliclock import __version__  # noqa: E402

ZIP_INCLUDE = [
    "README.md",
    "LICENSE",
    "THIRD_PARTY_NOTICES.md",
    "docs/screenshots/hero.png",
    "docs/screenshots/panel_compact.png",
    "docs/screenshots/panel_expanded.png",
    "docs/screenshots/panel_dark.png",
    "docs/screenshots/panel_dark_expanded.png",
    "docs/screenshots/panel_master_off.png",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--exe",
        type=Path,
        default=ROOT / "dist" / "RelicLock.exe",
        help="path to the built PyInstaller executable",
    )
    args = parser.parse_args()

    exe_src = args.exe.resolve()
    if not exe_src.is_file():
        raise SystemExit(f"built executable not found: {exe_src}")

    release = ROOT / "release"
    release.mkdir(parents=True, exist_ok=True)
    stem = f"RelicLock-v{__version__}-win-x64"
    exe_dst = release / f"{stem}.exe"
    zip_dst = release / f"{stem}.zip"

    shutil.copy2(exe_src, exe_dst)

    with zipfile.ZipFile(zip_dst, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.write(exe_dst, f"{stem}/RelicLock.exe")
        for relative in ZIP_INCLUDE:
            source = ROOT / relative
            if not source.is_file():
                raise SystemExit(f"required release file missing: {source}")
            zf.write(source, f"{stem}/{relative}")
        for source in sorted((ROOT / "licenses").glob("*")):
            if source.is_file():
                zf.write(source, f"{stem}/licenses/{source.name}")

    checksum_lines = []
    for asset in (exe_dst, zip_dst):
        checksum_lines.append(f"{sha256(asset)}  {asset.name}")
    sums_path = release / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    for asset in (exe_dst, zip_dst, sums_path):
        print(f"{asset.name}\t{asset.stat().st_size:,} bytes")
    print(f"version: {__version__}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
