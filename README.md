# Лабораторная работа «Три бизнеса, один релиз»

Вариант 1 — «Последняя коробка»: резервирование товаров.

## Установка и запуск (Python 3.12)

Linux / macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app:app
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app:app
```

Начальные данные берутся из `examples/config.json`. Другой файл задаётся переменной `APP_CONFIG`.

## Демонстрационный сценарий

Запустите сервер заново и выполните запросы по порядку на странице
http://127.0.0.1:8000/docs или через curl (в PowerShell удобнее `/docs`).

| № | Запрос | Тело | Ожидаемый ответ |
|---|--------|------|-----------------|
| 1 | `POST /reservations` | `{"id":"r1","sku":"A","quantity":5}` | 201 `{"id":"r1"}` |
| 2 | `POST /reservations` | `{"id":"r2","sku":"A","quantity":1}` | 409 `{"detail":"insufficient_stock"}` |
| 3 | `DELETE /reservations/r1` | — | 204, пустое тело |
| 4 | `POST /reservations` | `{"id":"r2","sku":"A","quantity":1}` | 201 `{"id":"r2"}` |
| 5 | `GET /state` | — | 200 `{"available":{"A":4},"active_ids":["r2"]}` |

```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r1","sku":"A","quantity":5}'
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
curl -i http://127.0.0.1:8000/state
```

## Проверки

```bash
python -m pytest -q
ruff check .
```

## Запуски GitHub Actions из одного PR

- Запуск с ошибкой: https://github.com/gor2007arutyunyan/pythonlab1/actions/runs/51906322154/job/160481138562?pr=1
- Запуск после исправления: https://github.com/gor2007arutyunyan/pythonlab1/actions/runs/51906793571/job/160482626808?pr=1
