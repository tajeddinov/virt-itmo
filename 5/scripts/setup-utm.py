from pathlib import Path
import plistlib
import subprocess
import uuid


ROOT = Path(__file__).resolve().parent.parent
VM = ROOT / "Proxmox-Lab5.utm"
CONFIG = VM / "config.plist"
if CONFIG.exists():
    raise FileExistsError(f"Preserving existing configuration: {CONFIG}")
DATA = VM / "Data"
DATA.mkdir(parents=True, exist_ok=True)
DISK = DATA / "proxmox.img"
if not DISK.exists():
    with DISK.open("wb") as stream:
        stream.truncate(64 * 1024**3)
ISO = DATA / "proxmox-installer.iso"
if not ISO.exists():
    ISO.hardlink_to(ROOT / "images/proxmox-ve_9.2-1-arm64.iso")
EFI = DATA / "efi_vars.fd"
if not EFI.exists():
    subprocess.run([
        "swift", "-e", "import Foundation; import Virtualization; "
        "_ = try VZEFIVariableStore(creatingVariableStoreAt: "
        f"URL(fileURLWithPath: {str(EFI)!r}))".replace("'", '"'),
    ], check=True)
config = {
    "Backend": "Apple",
    "ConfigurationVersion": 4,
    "Information": {
        "Name": "Proxmox-Lab5",
        "UUID": str(uuid.uuid4()).upper(),
        "Icon": "linux",
        "IconCustom": False,
    },
    "System": {
        "Architecture": "aarch64",
        "CPUCount": 4,
        "MemorySize": 8192,
        "Boot": {
            "OperatingSystem": "Linux",
            "UEFIBoot": True,
            "EfiVariableStoragePath": "efi_vars.fd",
        },
        "GenericPlatform": {},
    },
    "Drive": [
        {"Identifier": str(uuid.uuid4()), "ImageName": "proxmox.img", "ReadOnly": False, "Nvme": False},
        {"Identifier": str(uuid.uuid4()), "ImageName": "proxmox-installer.iso", "ReadOnly": True, "Nvme": True},
    ],
    "Network": [
        {"Mode": "Shared", "MacAddress": "02:05:00:00:00:01"},
        {"Mode": "Host", "MacAddress": "02:05:00:00:00:02"},
    ],
    "Serial": [{"Mode": "Ptty"}],
    "Display": [{"WidthPixels": 1280, "HeightPixels": 800, "PixelsPerInch": 80, "DynamicResolution": True}],
    "Virtualization": {
        "Audio": False, "Balloon": True, "Entropy": True,
        "Keyboard": "Generic", "Pointer": "Mouse",
        "ClipboardSharing": True, "Rosetta": False,
    },
}
CONFIG.write_bytes(plistlib.dumps(config))
print(f"Created {VM}")
print(f"VM UUID: {config['Information']['UUID']}")
