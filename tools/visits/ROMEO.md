# Задача для Romeo: счётчик посетителей girisimciler.zgo.design

Один файл на Python без зависимостей (нужен Python 3.11+). Работает на VPS рядом с comments.zgo.design.
Сам сервис комментариев, его базу и настройки не менять. Секретов и ключей здесь нет.

## 1. Файлы

```bash
sudo mkdir -p /opt/visits && cd /opt/visits
B=https://raw.githubusercontent.com/zhigulingo/Magic/claude/zen-meitner-sjzfb5/tools/visits
sudo curl -fsSO $B/server.py && sudo curl -fsSO $B/test_server.py
python3 -B test_server.py        # должно вывести: all checks passed
```

## 2. Сервис: `/etc/systemd/system/visits.service`

```ini
[Unit]
Description=Visitor counter for girisimciler.zgo.design
After=network.target

[Service]
ExecStart=/usr/bin/python3 -B /opt/visits/server.py
Environment=VISITS_DB=/var/lib/visits/visits.db VISITS_PORT=8790
DynamicUser=yes
StateDirectory=visits
ProtectSystem=strict
ProtectHome=yes
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
ss -ltn | grep 8790              # порт должен быть свободен; если занят, поменять VISITS_PORT и порт в Caddy
sudo systemctl daemon-reload && sudo systemctl enable --now visits
curl -s http://127.0.0.1:8790/visits/stats     # {"since": ..., "total": 0, "days": []}
```

## 3. Caddy

Сначала сделать копию Caddyfile. В блок `comments.zgo.design` добавить, остальное не трогать:

```
    handle /visits/* {
        reverse_proxy 127.0.0.1:8790
    }
    log_skip /visits/*
```

`log_skip` нужен, чтобы IP посетителей не попадали в журнал (Caddy 2.8+; в старых версиях директива называется `skip_log`).
Если Caddy работает в Docker, 127.0.0.1 внутри контейнера не ведёт на сервер: напиши, как у тебя устроена сеть,
и не открывай порт 8790 наружу.

```bash
sudo caddy validate --config /etc/caddy/Caddyfile && sudo systemctl reload caddy
```

## 4. Проверка снаружи

```bash
curl -si https://comments.zgo.design/visits/stats
curl -s -o /dev/null -w '%{http_code}\n' https://comments.zgo.design/visits/hit -X POST -d '{}'     # 400: чужой Origin
```

В первом ответе должны быть код 200 и ровно один заголовок `access-control-allow-origin: https://girisimciler.zgo.design`.
Проверить, что комментарии на сайте по-прежнему открываются.

## 5. Ответ Глебу

Прислать вывод пункта 4. Сайт подключается сам при ближайшем ежедневном сборе или сразу, когда об этом узнает Claude.

Отчёт для Глеба и Суде, откуда приходят люди (по запросу):

```bash
sudo VISITS_DB=/var/lib/private/visits/visits.db python3 -B /opt/visits/server.py report 7
```

Откат: убрать блок из Caddyfile, `sudo systemctl reload caddy`, `sudo systemctl disable --now visits`. Базу не удалять.
