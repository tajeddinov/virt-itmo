import hashlib
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent.parent
URL = "https://ftp.yandex.ru/mirrors/download.proxmox.com/iso/proxmox-ve_9.2-1-arm64.iso"
SIZE = 1581182976
SHA256 = "b1619dcd1f5b1a6d67d77b59e7e2fa2033174551d1e1b9dc22b2171ec093abbd"
DEST = ROOT / "images/proxmox-ve_9.2-1-arm64.iso"


if __name__ == "__main__":
    DEST.parent.mkdir(exist_ok=True)
    if not DEST.exists() or DEST.stat().st_size != SIZE:
        subprocess.run([
            "curl", "--fail", "--show-error", "--location", "--connect-timeout", "10",
            "--continue-at", "-", "--output", str(DEST), URL,
        ], check=True)
    if DEST.stat().st_size != SIZE:
        raise ValueError("Unexpected ISO length")
    with DEST.open("rb") as stream:
        checksum = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    digest = checksum.hexdigest()
    if digest != SHA256:
        raise ValueError(f"SHA256 mismatch: {digest}")
    print(f"Verified SHA256: {digest}", flush=True)
