#!/bin/sh
set -eu

qm create 100 \
    --name TadzheddinovRamil \
    --arch aarch64 \
    --machine virt \
    --bios ovmf \
    --cpu host \
    --sockets 1 \
    --cores 1 \
    --memory 2048 \
    --scsihw virtio-scsi-pci \
    --scsi0 local-lvm:32 \
    --scsi1 local:iso/debian-13.7.0-arm64-lab5.iso,media=cdrom \
    --efidisk0 local-lvm:1,efitype=4m \
    --net0 virtio,bridge=vmbr1 \
    --serial0 socket \
    --vga serial0 \
    --agent enabled=1 \
    --boot 'order=scsi1;scsi0'
qm start 100
qm status 100
qm config 100
