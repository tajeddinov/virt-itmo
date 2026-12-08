# virt-itmo

Материалы лабораторных работ ИТМО по виртуализации: задания, отчёты, конфигурации, скриншоты и результаты выполнения команд.

| Лабораторная | Тема | Материалы |
|---|---|---|
| 1 | VirtualBox: установка гостевых ОС | [Задание](1/lab_tv_1.docx), [отчёт](1/report_virtualization_1.docx) |
| 2 | Гипервизоры в Unix, GNOME Boxes и libvirt | [Задание](2/task.docx), [материалы и отчёты](2/) |
| 3 | Docker, Docker Compose, Nextcloud и Portainer | [Задание](3/task.docx), [отчёт](3/report_virtualization_3.docx), [Compose](3/compose/) |
| 4 | LXC/LXD: контейнеры, ограничения ресурсов и сервисы | [Задание](4/task.docx), [отчёт](4/report_virtualization_4.docx) |
| 5 | Proxmox VE: виртуальная машина Debian и контейнер Alpine | [Задание](5/Lab-5.pdf), [отчёт](5/report_virtualization_5.docx), [описание стенда](5/README.md) |

Общие требования: [lab_tv_reqs.docx](lab_tv_reqs.docx).

## Docker Compose

Для лабораторной 3 скопируйте `3/compose/.env.example` в `3/compose/.env`, укажите свою фамилию и имя пользователя Docker Hub.

Пароли в примерах лабораторной 3 относятся к учебному стенду. Перед использованием конфигураций задайте собственные пароли.

## Локальные файлы

Образы установщиков, диски виртуальных машин, данные Nextcloud/MariaDB, приватные SSH-ключи, локальные файлы `.env` и каталог `.local` не включены в репозиторий. Для лабораторной 5 порядок подготовки стенда описан в [REPRODUCE.md](5/docs/REPRODUCE.md).
