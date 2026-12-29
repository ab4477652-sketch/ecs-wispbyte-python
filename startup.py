#!/usr/bin/env python3
"""Install the current ECS agent build and run it in the foreground on Wispbyte."""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

SERVER_URL = os.environ.get(
    "ECS_SERVER_URL",
    "wss://electro-commander.onrender.com/ws/device",
).strip()
ARCHIVE_URL = os.environ.get(
    "ECS_AGENT_ARCHIVE_URL",
    "https://electro-commander.onrender.com/download/agent.tar.gz",
).strip()
CONFIG_DIR = Path(
    os.environ.get(
        "ECS_CONFIG_DIR",
        str(Path.home() / ".config" / "electro-commander"),
    )
).expanduser()


def _safe_extract_agent(archive_bytes: bytes, destination: Path) -> Path:
    """Extract only regular files/directories beneath destination/agent."""
    root = destination.resolve()
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as archive:
        for member in archive.getmembers():
            target = (root / member.name).resolve()
            if target != root and root not in target.parents:
                raise RuntimeError(f"Unsafe path in ECS archive: {member.name}")
            if member.issym() or member.islnk() or member.isdev():
                raise RuntimeError(f"Unsupported link/device in ECS archive: {member.name}")
        archive.extractall(root)
    agent_dir = root / "agent"
    if not (agent_dir / "pyproject.toml").is_file():
        raise RuntimeError("Downloaded archive does not contain agent/pyproject.toml")
    return agent_dir


def install_ecs() -> None:
    if sys.version_info < (3, 11):
        raise RuntimeError("ECS requires Python 3.11 or newer. Select Python 3.11+ in Wispbyte.")

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_DIR.chmod(0o700)
    os.environ["ECS_CONFIG_DIR"] = str(CONFIG_DIR)
    os.environ["ECS_SERVER_URL"] = SERVER_URL

    print(f"[ECS] Downloading current agent from {ARCHIVE_URL}", flush=True)
    request = urllib.request.Request(
        ARCHIVE_URL,
        headers={"User-Agent": "ECS-Wispbyte-Python-Launcher/1.0"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        archive_bytes = response.read()

    with tempfile.TemporaryDirectory(prefix="ecs-wispbyte-") as temporary:
        agent_dir = _safe_extract_agent(archive_bytes, Path(temporary))
        command = [
            sys.executable, "-m", "pip", "install",
            "--disable-pip-version-check", "--no-warn-script-location",
            "--upgrade", str(agent_dir),
        ]
        print("[ECS] Installing/updating Electro Commander...", flush=True)
        subprocess.run(command, check=True)

    print("[ECS] Agent installation is ready.", flush=True)


def main() -> None:
    print("Electro Commander — Wispbyte Python startup", flush=True)
    try:
        install_ecs()
    except Exception as exc:
        print(f"[ECS] Startup installation failed: {exc}", file=sys.stderr, flush=True)
        raise SystemExit(1) from exc

    print("[ECS] Starting the device agent. Complete pairing in the server console if prompted.", flush=True)
    # Keep ECS in the foreground so Wispbyte can supervise and display its output.
    result = subprocess.run(
        [sys.executable, "-c", "from ecs_agent.cli import main; main()"],
        env=os.environ.copy(),
        check=False,
    )
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
