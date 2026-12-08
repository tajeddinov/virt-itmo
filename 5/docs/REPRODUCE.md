# Порядок установки

Это описание установки нового пустого стенда. В готовой лабораторной VM 100 и
CT 200 уже существуют. Не запускать команды создания повторно поверх них.
Рабочая папка всех локальных команд: `/Users/ramil/Projects/itmo/virtualization/5`.

1. Использована подписанная UTM 5.0.9 из официального релиза:
   https://github.com/utmapp/UTM/releases/tag/v5.0.9. Копия приложения находится
   в `.local/UTM.app`. Установленный `/Applications/UTM.app` не заменялся.
2. Proxmox VE 9.2-1 ARM64 скачан с зеркала Yandex и сверен с SHA256 официальной
   страницы: https://www.proxmox.com/en/downloads/proxmox-virtual-environment/iso/for-arm64-proxmox-ve-9-2-iso-installer.
   Команда: `python3 scripts/download-proxmox.py`.
   SHA256: `b1619dcd1f5b1a6d67d77b59e7e2fa2033174551d1e1b9dc22b2171ec093abbd`.
3. Debian 13.7.0 ARM64 netinst получен с
   `https://cdimage.debian.org/debian-cd/current/arm64/iso-cd/debian-13.7.0-arm64-netinst.iso`.
   SHA512 сверен с официальным SHA512SUMS:
   `cff08e2f29c2846f0503fe57ad1085b5067f29acab444acdf7cdf5b10f2a11140a0e87828e4ffeb9828d188053690467ebe50151c142551d6053fc3288808b86`.
   URL `current` меняется со временем. Сохранённый ISO и хеш фиксируют версию этой работы.
4. `python3 scripts/setup-utm.py` создаёт новую UTM VM, 4 CPU, 8192 MiB, 64 GiB,
   UEFI, Shared и Host Only. Скрипт сохраняет существующий config.plist и не
   перезаписывает готовую машину. Swift из Xcode Command Line Tools нужен для
   создания хранилища EFI. NVMe для установочного ISO нужен потому, что initramfs
   Proxmox не ищет носитель на VirtIO block.
5. VM открыта в `.local/UTM.app`, Proxmox установлен через TUI с официального ISO.
   Принята лицензия, выбран диск 64 GiB, hostname `pve-lab5.lab.internal`, nic0,
   адрес 192.168.64.4/24, gateway 192.168.64.1. Пароль root задан локально.
   Установочная Europe/Vienna после установки изменена на Europe/Moscow.
6. Сгенерированы отдельные пароли для четырёх учётных записей в приватном JSON,
   SSH-ключ Ed25519 и отдельный known_hosts. Файл `ssh_config` задаёт IdentitiesOnly
   и проверку ключей серверов. Публичный ключ добавлен root Proxmox через
   `ssh-copy-id -F ssh_config pve-lab5`, с вводом пароля. Сам пароль в команды
   и отчёт не включён.
7. На Proxmox выполнено:

   ```sh
   ssh -F ssh_config pve-lab5 'sh -s' < scripts/configure-proxmox.sh
   ssh -F ssh_config pve-lab5 'sh -s' < scripts/configure-nested-kvm.sh
   ssh -F ssh_config pve-lab5 'systemctl reboot'
   ```

   `configure-proxmox.sh` предназначен для исходной конфигурации установщика,
   где второй интерфейс уже называется nic1. Сохраняется резервная копия.
   Повторный запуск при существующем vmbr1 прекращается без правки сети.
   `configure-nested-kvm.sh` задаёт параметры GIC в GRUB. После перезагрузки
   проверены строка ядра и `GICv3 sysreg trapping enabled ([G0G1C], reduced performance)`.
8. После перезапуска VM на Mac выполнено
   `sudo sh scripts/configure-mac-network.sh`. Проверены ping 10.10.10.1 и HTTPS.
9. Для создания установочного ISO Debian использован `xorriso` из Debian:

   ```sh
   ssh -F ssh_config pve-lab5 'apt-get update -o Dir::Etc::sourcelist=sources.list.d/debian.sources -o Dir::Etc::sourceparts=-'
   ssh -F ssh_config pve-lab5 'apt-get install -y xorriso'
   sh scripts/install-debian.sh
   ```

   Зависимости локальной подготовки: Python 3, curl, OpenSSH,
   `/opt/homebrew/opt/openssl@3/bin/openssl`. Скрипт `prepare-debian.py` читает
   `.local/credentials.json` и `.local/lab_ed25519.pub`. Он создаёт приватный
   preseed с хешами паролей и статической сетью, сохраняет стандартную загрузку
   Debian ISO через xorriso replay. Установка выполняется с ISO, облачный образ
   не используется. VM создана командой qm, параметры проверены в Hardware GUI.
   Это адаптация шага Create VM к автоматической установке ARM64.
10. Консоль установщика доступна через `ssh -tt -F ssh_config pve-lab5 'qm terminal 100'`.
    После окончания установки выполнено:

    ```sh
    ssh -F ssh_config pve-lab5 'qm set 100 --boot order=scsi0 --scsi1 none,media=cdrom'
    ```

    В фактическом запуске установщик успел начать повторную загрузку с ISO,
    поэтому после отключения привода сделан `qm reset 100`. Debian загрузилась
    с диска. На готовой системе reset повторять не нужно.
11. Каталог Proxmox обновлён командой `pveam update` с проверкой подписей.
    Из-за недоступного адреса CDN добавлена запись
    `66.70.154.82 download.proxmox.com` в `/etc/hosts` Proxmox.
    Через local → CT Templates → Templates скачан
    `alpine-3.24-default_20261105_arm64.tar.xz`. GUI подтвердил checksum verified.
12. Через Create CT создан CT 200: ct-test, ARM64 template, local-lvm:2,
    1 core, 256 MiB, unprivileged, nesting выключен, vmbr1,
    10.10.10.20/24, gw 10.10.10.1, DNS 1.1.1.1. Пароль root введён из приватного
    файла, в отчёт не попал. Задача vzcreate завершена со статусом OK.
13. Выполнены `pct start 200`, `pct enter 200`, проверки сети и
    `apk add --no-cache traceroute`. Для записи результатов также использован
    `pct exec 200 -- <команда>`.
14. В консоли Debian под root выполнены `apt update`,
    `apt install -y openssh-server traceroute`, `systemctl enable --now ssh`.
    Пакеты уже были установлены preseed. Состояние службы и порт проверены,
    прямое подключение с Mac выполнено под ramil. В обе стороны проверен ping
    между гостями. Подробные журналы перечислены в ACCEPTANCE.md.

Итоговая версия скриптов включает необходимые параметры serial0 и Guest Agent.
Стенд установлен и проверен поэтапно. После подготовки итоговых скриптов он не
удалялся и не устанавливался повторно с нуля.
