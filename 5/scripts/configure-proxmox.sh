#!/bin/sh
set -eu

if grep -q '^iface vmbr1 ' /etc/network/interfaces; then
    echo 'vmbr1 already exists. Preserving the current network configuration.' >&2
    exit 1
fi
cp /etc/network/interfaces /etc/network/interfaces.bak
sed -i '/^iface nic1 inet manual$/i auto nic1' /etc/network/interfaces
cat >> /etc/network/interfaces <<'EOF'

auto vmbr1
iface vmbr1 inet static
    address 10.10.10.1/24
    bridge-ports nic1
    bridge-stp off
    bridge-fd 0
    post-up iptables -t nat -A POSTROUTING -s '10.10.10.0/24' -o vmbr0 -j MASQUERADE
    post-down iptables -t nat -D POSTROUTING -s '10.10.10.0/24' -o vmbr0 -j MASQUERADE
EOF
printf 'net.ipv4.ip_forward=1\n' > /etc/sysctl.d/99-pve-lab.conf
sysctl --system
ifreload -a
timedatectl set-timezone Europe/Moscow
sed -i 's/^nameserver .*/nameserver 1.1.1.1/' /etc/resolv.conf
ip -br address
ip route
sysctl net.ipv4.ip_forward
iptables -t nat -S POSTROUTING
