#!/bin/sh
set -eu

bridge=$(/sbin/ifconfig | /usr/bin/awk '
    /^bridge[0-9]+:/ { interface=$1; sub(/:$/, "", interface) }
    $1 == "inet" && $2 == "192.168.160.1" { print interface }
')
if [ -z "$bridge" ] || [ "$(printf '%s\n' "$bridge" | /usr/bin/wc -l | /usr/bin/tr -d ' ')" != 1 ]; then
    echo 'Start Proxmox-Lab5 with its Host Only adapter before configuring the Mac.' >&2
    exit 1
fi
if ! /sbin/ifconfig "$bridge" | /usr/bin/awk '$1 == "inet" && $2 == "10.10.10.254" { found=1 } END { exit !found }'; then
    /sbin/ifconfig "$bridge" inet 10.10.10.254 netmask 255.255.255.0 alias
fi
/sbin/ifconfig "$bridge"
