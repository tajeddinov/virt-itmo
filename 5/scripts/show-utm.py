from pathlib import Path
import plistlib

root = Path(__file__).resolve().parent.parent
config = plistlib.loads((root / 'Proxmox-Lab5.utm/config.plist').read_bytes())
print('VM:', config['Information']['Name'])
print('Backend:', config['Backend'])
print('Architecture:', config['System']['Architecture'])
print('CPU:', config['System']['CPUCount'])
print('RAM MiB:', config['System']['MemorySize'])
print('UEFI:', config['System']['Boot']['UEFIBoot'])
for i, adapter in enumerate(config['Network']):
    print(f"NIC {i}: {adapter['Mode']}, MAC {adapter['MacAddress']}")
