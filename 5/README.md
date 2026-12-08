# Лабораторная работа 5. Proxmox VE

Стенд установлен и проверен на MacBook M3 Pro, macOS 26.4.1.
Proxmox VE 9.2.9 работает в Apple Virtualization через отдельную копию UTM 5.0.9.
Внутри запущены Debian 13.7 в KVM и Alpine 3.24.4 в unprivileged LXC.
Docker для этого стенда не используется.

## Открыть готовый стенд

Из этой папки:

```sh
open .local/UTM.app
```

В UTM запустить **Proxmox-Lab5**. Файлы машины находятся в `Proxmox-Lab5.utm`.
Исходные Windows и Ubuntu в UTM не изменены.

После запуска внешней VM назначить адрес внутреннему интерфейсу Mac:

```sh
sudo sh scripts/configure-mac-network.sh
```

Права администратора нужны только для адреса интерфейса macOS.
UTM пересоздаёт этот интерфейс после остановки внешней VM, поэтому адрес нужно
восстанавливать при следующем запуске. Скрипт находит Host Only по адресу
192.168.160.1 и добавляет 10.10.10.254/24 без изменения основного шлюза Mac.
При повторном вызове существующий адрес сохраняется.

Открыть [Proxmox VE](https://10.10.10.1:8006). Сертификат стенда самоподписанный.
Вход: `root`, realm **Linux PAM standard authentication** (`root@pam`).
Пароли находятся только в `.local/credentials.json` с правами `0600`:
`proxmox_root`, `debian_root`, `debian_ramil`, `alpine_root`.
Не включать этот файл и `.local` в сдаваемый архив или публичный репозиторий.

Если гости остановлены, запустить их кнопкой Start в Proxmox либо командами:

```sh
ssh -F ssh_config pve-lab5 'qm start 100'
ssh -F ssh_config pve-lab5 'pct start 200'
ssh -F ssh_config debian-lab5
```

Последняя команда подключается **напрямую с Mac** к 10.10.10.10 под пользователем
`ramil` с ключом из `.local/lab_ed25519`. SSH проверяет сохранённые ключи серверов.
Для пароля вместо ключа:

```sh
ssh -F ssh_config -o PubkeyAuthentication=no debian-lab5
```

Ключ Proxmox использует внешний адрес 192.168.64.4, чтобы управлять стендом до
восстановления Host Only. Веб-интерфейс по заданию проверен именно на 10.10.10.1.

## Конфигурация

| Система | CPU | RAM | Диск | Сеть |
|---|---:|---:|---:|---|
| Proxmox-Lab5 | 4 | 8192 MiB | 64 GiB sparse | Shared + Host Only |
| VM 100 TadzheddinovRamil | 1 socket, 1 core | 2048 MiB | 32 GiB | VirtIO, vmbr1, 10.10.10.10/24 |
| CT 200 ct-test | 1 core | 256 MiB | 2 GiB | unprivileged, vmbr1, 10.10.10.20/24 |

`vmbr0`: 192.168.64.4/24, шлюз 192.168.64.1, порт nic0.
`vmbr1`: 10.10.10.1/24, порт nic1. Шлюз гостей 10.10.10.1, DNS 1.1.1.1.
Mac: 10.10.10.254/24. Для Debian включены UEFI, serial0 и QEMU Guest Agent.
ISO Debian после установки отключён, загрузка идёт с scsi0.
CT использует стандартный swap 512 MiB дополнительно к RAM 256 MiB.

Вложенный KVM на этом Mac потребовал параметры ядра Proxmox:

```text
kvm-arm.vgic_v3_group0_trap=1
kvm-arm.vgic_v3_group1_trap=1
kvm-arm.vgic_v3_common_trap=1
```

Они записаны в `/etc/default/grub.d/99-lab5-nested.cfg` и применены перезагрузкой.
Без них Debian зависала при инициализации устройств. После изменения система
установилась и загрузилась с диска. Используется аппаратный KVM, эмуляция TCG
не включалась. Консоль Debian в Proxmox работает через serial0.

Для загрузки каталога и шаблона Proxmox пришлось выбрать доступный адрес его
официального CDN. В `/etc/hosts` Proxmox добавлено:

```text
66.70.154.82 download.proxmox.com
```

Исходная DNS-выдача 51.91.38.34 была недоступна. Подписи каталога и контрольная
сумма шаблона проверены штатными средствами Proxmox. Это адрес, проверенный
17.11.2026. При будущей недоступности нужно заново проверить DNS CDN.

## Результаты

- Обе гостевые системы: ping шлюза, 77.88.8.8 и ya.ru, по 4 ответа без потерь.
- Debian → Alpine и Alpine → Debian: по 4 ответа без потерь.
- traceroute в обеих системах: 10.10.10.1, затем 192.168.64.1, далее `*`.
  Полный внешний маршрут не получен. Успешный ping подтверждает доступность
  конечного IP, а ping ya.ru дополнительно подтверждает разрешение DNS.
- OpenSSH Debian: enabled, active (running), TCP 22.
- Прямое SSH-подключение с Mac: ramil, uid 1000, Debian 13.7.
- Mac → Proxmox: ping без потерь, HTTPS 200 на 10.10.10.1:8006.

Отчёт: `report_virtualization_5.docx`.
Скриншоты: `docs/figures/`. Результаты команд: `raw/`.
В `raw/` сохранены также журналы диагностики, они включают неудачные попытки
до исправления GIC и сетевых настроек. Итоговые результаты выделены в
[docs/ACCEPTANCE.md](docs/ACCEPTANCE.md).

## Повторить установку

Готовый стенд пересоздавать не нужно. История установки и команды приведены в
[docs/REPRODUCE.md](docs/REPRODUCE.md), план в [PLAN.md](PLAN.md).

Сборка отчёта использует локальный skill gost-report:

```sh
GOST_REPORT_CONFIG=/dev/null python3 /Users/ramil/.codex/skills/gost-report/scripts/ensure_env.py .gost-report/build.py
```

## Остановка

Через Proxmox выполнить Shutdown для Debian 100 и Alpine 200, затем Shutdown
узла pve-lab5. После выключения узла остановить Proxmox-Lab5 в UTM, если окно
ещё открыто. Не закрывать UTM принудительно во время записи на диски.
