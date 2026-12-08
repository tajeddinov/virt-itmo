# Проверка задания Lab-5.pdf

Проверено 17.11.2026 на работающем стенде.

| Требование | Подтверждение |
|---|---|
| Proxmox с ISO, 2 адаптера | Proxmox-Lab5.utm/config.plist, p1-installer-summary.png, p1-utm-settings.png |
| Nested KVM | raw/p1-final-network.txt, kernel sysreg trapping enabled, работающая Debian |
| Mac 10.10.10.254/24 | raw/mac-host-only.txt, raw/p1-mac-ping.txt |
| vmbr1 .1, vmbr0 внешний, NAT, ip_forward | raw/p1-final-network.txt, p1-proxmox-network.png, p1-network-checks.png |
| GUI https://10.10.10.1:8006 | HTTPS 200 в raw/p1-mac-ping.txt, скриншоты GUI |
| Debian 13, VM 100, имя, CPU/RAM/диск/VirtIO | raw/p2-final-vm-config.txt, p2-vm-hardware.png |
| Debian установлена с ISO и загружается с диска | raw/p2-debian-installed.txt, boot order=scsi0 и ISO none |
| Статическая сеть Debian, DNS | raw/p2-debian-network.txt, raw/final-configs.txt |
| Debian ping .1, 77.88.8.8, ya.ru | raw/p2-debian-network.txt, по 4/4 без потерь |
| Debian traceroute | raw/p2-debian-network.txt, p2-debian-traceroute.png |
| Актуальный Alpine ARM64 template | raw/p3-template-catalog.txt, p3-alpine-catalog.png, p3-template-downloaded.png |
| CT 200, ct-test, 2 GiB, 1 core, 256 MiB, unprivileged | raw/final-configs.txt, задача vzcreate status OK, p3-ct-confirm.png |
| Alpine .20, vmbr1, gw .1, DNS 1.1.1.1 | raw/final-configs.txt, raw/p3-alpine-network.txt |
| pct start и pct enter | CT работает, интерактивно проверены id, версия Alpine и маршрут |
| Alpine ping .1, 77.88.8.8, ya.ru | raw/p3-alpine-network.txt, по 4/4 без потерь |
| Alpine traceroute установлен и запущен | raw/p3-alpine-network.txt, p3-alpine-traceroute.png |
| Debian → Alpine, Alpine → Debian | raw/p4-debian-to-alpine.txt, raw/p4-alpine-to-debian.txt, 0% потерь |
| OpenSSH установлен, enabled, active, TCP 22 | raw/p5-root-console.txt, raw/p5-ssh-server.txt, raw/p5-ssh-from-mac.txt |
| SSH с Mac под обычным пользователем | raw/p5-ssh-from-mac.txt, p5-direct-ssh.png, uid 1000 |
| Отчёт, пять частей, контрольные вопросы | report_virtualization_5.docx, .gost-report/build.py |

## Адаптации и границы результата

- Вместо x86 VT-x/AMD-V используется ARM64 nested KVM на Apple M3 Pro.
- Вместо GUI Create VM применён qm с теми же ресурсами и сетью. ISO передан
  через scp, установка Debian автоматизирована preseed. Параметры проверены
  через GUI. Alpine создан через GUI, как указано в задании.
- Полный внешний маршрут traceroute не получен. После двух шлюзов идут `*`.
  Ping конечного IP и домена успешен. Внешние маршрутизаторы не изменялись.
- Адрес Mac временный, после остановки внешней VM применяется повторно.
- Диски гостей thin provisioned, их логические лимиты 32 и 2 GiB. Проверенная
  занятая ёмкость укладывается в local-lvm. Это учебный стенд, заполнение обоих
  дисков до лимита не проверялось и потребует расширения thin pool.
- Журнал root-консоли подтверждает apt и enable ssh. Последующая запись
  systemctl status оборвалась при работе с serial terminal. Состояние службы
  отдельно успешно проверено через Guest Agent и прямой SSH.
- Итоговые установочные скрипты проверены синтаксически. Полная повторная
  установка из них не выполнялась.

## Проверка файлов

- Python-скрипты проверены py_compile, shell-скрипты командой sh -n.
- Повторный install-debian.sh на готовом стенде прекращается до изменений:
  `VM 100 already exists. Preserving it.`
- Скрипт назначения адреса Mac повторно выполнен при существующем alias.
- Итоговый DOCX собран без ошибок валидатора gost-report.
- DOCX отрендерен штатным render_docx.py. Проверены все 24 страницы.
  После последних двух исправлений остальные 22 PNG совпали побайтно с
  просмотренной версией, изменённые страницы 9 и 14 проверены отдельно.
- В исходниках отчёта, скриптах и текстовых журналах не обнаружены значения
  паролей из приватного файла. Внутри DOCX также выполнена проверка.
