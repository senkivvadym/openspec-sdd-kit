#!/usr/bin/env python3
"""Install a pinned, SHA256-verified standalone OpenSpec CLI binary (no Node.js)."""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

DEFAULT_VERSION = "v2.4.1"
RELEASE_BASE = "https://github.com/Fission-AI/OpenSpec/releases/download"


def detect_asset() -> tuple[str, str]:
    """Return (asset_filename, binary_name) for the current OS and CPU architecture."""
    sys_name = platform.system().lower()
    machine = platform.machine().lower()

    if machine in ("x86_64", "amd64"):
        arch = "x64"
    elif machine in ("aarch64", "arm64"):
        arch = "arm64"
    else:
        raise RuntimeError(f"Unsupported architecture: {machine}")

    if sys_name == "windows":
        return f"openspec-windows-{arch}.zip", "openspec.exe"
    if sys_name == "darwin":
        return f"openspec-darwin-{arch}.tar.gz", "openspec"
    if sys_name == "linux":
        suffix = "-musl" if is_musl_linux() else ""
        return f"openspec-linux-{arch}{suffix}.tar.gz", "openspec"

    raise RuntimeError(f"Unsupported operating system: {sys_name}")


def is_musl_linux() -> bool:
    """Best-effort detection for musl-based Linux distributions (e.g., Alpine)."""
    libc_name, _ = platform.libc_ver()
    if "musl" in libc_name.lower():
        return True
    try:
        proc = subprocess.run(
            ["ldd", "--version"],
            capture_output=True,
            text=True,
            check=False,
        )
        return "musl" in (proc.stdout + proc.stderr).lower()
    except OSError:
        return False


def default_install_dir() -> Path:
    if platform.system().lower() == "windows":
        local_app = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local_app) / "Programs" / "openspec"
    return Path.home() / ".local" / "bin"


def download_file(url: str, dest: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": "openspec-sdd-kit-installer"})
    with urllib.request.urlopen(req, timeout=60) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)


def verify_sha256(file_path: Path, sums_path: Path, asset: str) -> None:
    expected = None
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[-1].lstrip("*") == asset:
            expected = parts[0].lower()
            break
    if not expected:
        raise RuntimeError(f"Could not find checksum entry for {asset} in SHA256SUMS.")

    digest = hashlib.sha256()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    actual = digest.hexdigest().lower()
    if actual != expected:
        raise RuntimeError(f"SHA256 mismatch for {asset}: expected {expected}, got {actual}")


def extract_binary(archive_path: Path, install_dir: Path, binary_name: str) -> Path:
    """Extract binary atomically via a temporary file in install_dir to avoid ETXTBSY."""
    install_dir.mkdir(parents=True, exist_ok=True)
    target_path = install_dir / binary_name
    fd, tmp_name = tempfile.mkstemp(prefix=".openspec-tmp-", dir=str(install_dir))
    tmp_path = Path(tmp_name)

    try:
        os.close(fd)
        if archive_path.suffix == ".zip":
            with zipfile.ZipFile(archive_path) as zf:
                member = next((m for m in zf.namelist() if Path(m).name == binary_name), None)
                if not member:
                    raise RuntimeError(f"Binary '{binary_name}' not found inside {archive_path.name}")
                with zf.open(member) as src, tmp_path.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
        else:
            with tarfile.open(archive_path, "r:gz") as tf:
                member = next(
                    (m for m in tf.getmembers() if m.isfile() and Path(m.name).name == binary_name),
                    None,
                )
                if not member:
                    raise RuntimeError(f"Binary '{binary_name}' not found inside {archive_path.name}")
                extracted = tf.extractfile(member)
                if extracted is None:
                    raise RuntimeError(f"Could not read '{binary_name}' from {archive_path.name}")
                with extracted, tmp_path.open("wb") as dst:
                    shutil.copyfileobj(extracted, dst)
            tmp_path.chmod(tmp_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

        os.replace(tmp_path, target_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return target_path


def ensure_windows_user_path(install_dir: Path) -> None:
    """Add install_dir to Windows User PATH preserving existing entries, and broadcast WM_SETTINGCHANGE."""
    import ctypes
    import winreg  # type: ignore[import-not-found]

    normalized = str(install_dir.resolve()).rstrip("\\")
    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        "Environment",
        0,
        winreg.KEY_READ | winreg.KEY_SET_VALUE,
    ) as key:
        try:
            current, reg_type = winreg.QueryValueEx(key, "Path")
        except FileNotFoundError:
            current, reg_type = "", winreg.REG_EXPAND_SZ

        raw_segments = [seg for seg in current.split(";") if seg.strip()]
        normalized_existing = {seg.rstrip("\\").lower() for seg in raw_segments}
        if normalized.lower() not in normalized_existing:
            new_path = ";".join(raw_segments + [normalized])
            winreg.SetValueEx(key, "Path", 0, reg_type, new_path)
            try:
                result = ctypes.c_ulong(0)
                ctypes.windll.user32.SendMessageTimeoutW(  # type: ignore[attr-defined]
                    0xFFFF,  # HWND_BROADCAST
                    0x001A,  # WM_SETTINGCHANGE
                    0,
                    "Environment",
                    0x0002,  # SMTO_ABORTIFHUNG
                    5000,
                    ctypes.byref(result),
                )
            except Exception:
                pass
            print(f"Added {normalized} to Windows User PATH (open a new terminal to pick it up).")


def _run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Install a pinned, SHA256-verified standalone OpenSpec CLI binary."
    )
    parser.add_argument(
        "--version",
        default=os.environ.get("OPENSPEC_VERSION", DEFAULT_VERSION),
        help=f"OpenSpec release tag to install (default: {DEFAULT_VERSION})",
    )
    parser.add_argument(
        "--install-dir",
        default=os.environ.get("OPENSPEC_INSTALL_DIR", ""),
        help="Destination directory for the openspec binary",
    )
    parser.add_argument(
        "--keep-telemetry",
        action="store_true",
        help="Do not disable anonymous OpenSpec telemetry after installation",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned download URL and target path without modifying files",
    )
    args = parser.parse_args(argv)

    asset, binary_name = detect_asset()
    install_dir = Path(args.install_dir).expanduser() if args.install_dir else default_install_dir()
    base_url = f"{RELEASE_BASE}/{args.version}"

    if args.dry_run:
        print(f"[DRY-RUN] Would download {base_url}/{asset}")
        print(f"[DRY-RUN] Would verify SHA256 against {base_url}/SHA256SUMS")
        print(f"[DRY-RUN] Would install {binary_name} -> {install_dir / binary_name}")
        return 0

    with tempfile.TemporaryDirectory(prefix="openspec-install-") as tmp:
        tmp_dir = Path(tmp)
        archive_path = tmp_dir / asset
        sums_path = tmp_dir / "SHA256SUMS"

        print(f"Downloading OpenSpec {args.version} ({asset})...")
        download_file(f"{base_url}/{asset}", archive_path)
        download_file(f"{base_url}/SHA256SUMS", sums_path)
        verify_sha256(archive_path, sums_path, asset)
        exe_path = extract_binary(archive_path, install_dir, binary_name)

    if platform.system().lower() == "windows":
        ensure_windows_user_path(install_dir)
    else:
        path_entries = os.environ.get("PATH", "").split(os.pathsep)
        if str(install_dir.resolve()) not in {str(Path(p).resolve()) for p in path_entries if p}:
            print(f'Add to PATH: export PATH="{install_dir}:$PATH"')

    if not args.keep_telemetry:
        subprocess.run(
            [str(exe_path), "config", "set", "telemetry.enabled", "false"],
            capture_output=True,
            check=False,
        )

    ver_proc = subprocess.run([str(exe_path), "--version"], capture_output=True, text=True, check=True)
    print(f"Installed OpenSpec {ver_proc.stdout.strip()} to {exe_path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _run(argv)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
