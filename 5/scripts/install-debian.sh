#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
ssh -F ssh_config pve-lab5 'sh -s' <<'REMOTE'
if qm status 100 >/dev/null 2>&1; then
    echo 'VM 100 already exists. Preserving it.' >&2
    exit 1
fi
REMOTE
python3 scripts/prepare-debian.py
scp -F ssh_config images/debian-13.7.0-arm64-netinst.iso pve-lab5:/var/lib/vz/template/iso/
ssh -F ssh_config pve-lab5 'install -d -m 700 /root/lab5-debian'
scp -F ssh_config .local/debian-files/* pve-lab5:/root/lab5-debian/
ssh -F ssh_config pve-lab5 'sh -s' <<'REMOTE'
set -eu
xorriso -indev /var/lib/vz/template/iso/debian-13.7.0-arm64-netinst.iso \
    -outdev /var/lib/vz/template/iso/debian-13.7.0-arm64-lab5.iso \
    -boot_image any replay \
    -map /root/lab5-debian/grub.cfg /boot/grub/grub.cfg \
    -map /root/lab5-debian/preseed.cfg /preseed.cfg \
    -map /root/lab5-debian/lab5.pub /lab5.pub -commit
REMOTE
ssh -F ssh_config pve-lab5 'sh -s' < scripts/create-debian.sh
