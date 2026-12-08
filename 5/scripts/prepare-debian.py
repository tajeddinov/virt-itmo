import json
import os
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent.parent
PRIVATE = ROOT / ".local/debian-files"
PRIVATE.mkdir(exist_ok=True)
os.chmod(PRIVATE, 0o700)
credentials = json.loads((ROOT / ".local/credentials.json").read_text())


def password_hash(password):
    return subprocess.run(
        ["/opt/homebrew/opt/openssl@3/bin/openssl", "passwd", "-6", "-stdin"],
        input=password + "\n", text=True, capture_output=True, check=True,
    ).stdout.strip()


preseed = f"""d-i debian-installer/locale string en_US.UTF-8
d-i keyboard-configuration/xkb-keymap select us
d-i netcfg/choose_interface select auto
d-i netcfg/disable_autoconfig boolean true
d-i netcfg/get_ipaddress string 10.10.10.10
d-i netcfg/get_netmask string 255.255.255.0
d-i netcfg/get_gateway string 10.10.10.1
d-i netcfg/get_nameservers string 1.1.1.1
d-i netcfg/confirm_static boolean true
d-i netcfg/get_hostname string debian-lab5
d-i netcfg/get_domain string lab.internal
d-i mirror/country string manual
d-i mirror/http/hostname string deb.debian.org
d-i mirror/http/directory string /debian
d-i mirror/http/proxy string
d-i passwd/root-password-crypted password {password_hash(credentials['debian_root'])}
d-i passwd/user-fullname string Ramil Tadzheddinov
d-i passwd/username string ramil
d-i passwd/user-password-crypted password {password_hash(credentials['debian_ramil'])}
d-i clock-setup/utc boolean true
d-i time/zone string Europe/Moscow
d-i clock-setup/ntp boolean true
d-i partman-auto/disk string /dev/sda
d-i partman-auto/method string regular
d-i partman-auto/choose_recipe select atomic
d-i partman-partitioning/confirm_write_new_label boolean true
d-i partman/choose_partition select finish
d-i partman/confirm boolean true
d-i partman/confirm_nooverwrite boolean true
tasksel tasksel/first multiselect standard
d-i pkgsel/include string openssh-server qemu-guest-agent traceroute iputils-ping
d-i pkgsel/upgrade select none
popularity-contest popularity-contest/participate boolean false
d-i grub-installer/only_debian boolean true
d-i cdrom-detect/eject boolean true
d-i finish-install/reboot_in_progress note
d-i preseed/late_command string in-target install -d -m 700 -o ramil -g ramil /home/ramil/.ssh; cp /cdrom/lab5.pub /target/home/ramil/.ssh/authorized_keys; in-target chown ramil:ramil /home/ramil/.ssh/authorized_keys; in-target chmod 600 /home/ramil/.ssh/authorized_keys; in-target systemctl enable ssh qemu-guest-agent
"""
(PRIVATE / "preseed.cfg").write_text(preseed)
os.chmod(PRIVATE / "preseed.cfg", 0o600)
(PRIVATE / "lab5.pub").write_text((ROOT / ".local/lab_ed25519.pub").read_text())
(PRIVATE / "grub.cfg").write_text("""set timeout=3
set default=0
insmod gzio
menuentry 'Debian 13 ARM64 lab installation' {
    linux /install.a64/vmlinuz auto=true priority=critical preseed/file=/cdrom/preseed.cfg console=ttyAMA0,115200n8 --- console=ttyAMA0,115200n8
    initrd /install.a64/initrd.gz
}
""")
print("Prepared private Debian installation files")
