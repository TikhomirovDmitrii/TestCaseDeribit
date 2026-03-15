## Deribit Price Service

Приложение для периодического получения index price по `btc_usd` и `eth_usd` с биржи Deribit и предоставления сохранённых данных через внешнее API на FastAPI.

### Стек

- **FastAPI** — HTTP API.
- **PostgreSQL** — хранилище цен.
- **SQLAlchemy (async)** — доступ к БД.
- **Celery** — периодическая задача для опроса Deribit.
- **aiohttp** — клиент для Deribit API.

### Запуск локально

1. Установить зависимости:

   ```bash
   pip install -r requirements.txt
   ```

2. Запустить PostgreSQL локально и создать базу данных, например:

   - хост: `localhost`
   - порт: `5432`
   - пользователь: `postgres`
   - пароль: `postgres`
   - база: `deribit_prices`

3. (Опционально) создать файл `.env` с параметрами:

   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/deribit_prices
   DERIBIT_BASE_URL=https://test.deribit.com/api/v2
   CELERY_BROKER_URL=redis://localhost:6379/0
   CELERY_RESULT_BACKEND=redis://localhost:6379/0
   ```

4. Запустить FastAPI:

   ```bash
   uvicorn app.main:app --reload
   ```

5. Запустить Celery worker и beat (в отдельных терминалах):

   ```bash
   celery -A app.celery_app.celery_app worker --loglevel=info
   celery -A app.celery_app.celery_app beat --loglevel=info
   ```

После запуска каждые 60 секунд будет выполняться задача опроса Deribit и сохранения цен в БД.

### Запуск в Docker

1. Собрать и запустить сервисы через `docker-compose`:

   ```bash
   docker-compose up --build
   ```

2. После старта:

   - приложение будет доступно по адресу `http://localhost:8000`
   - документация Swagger — по адресу `http://localhost:8000/docs`
   - Celery worker и beat будут работать в отдельных контейнерах и раз в минуту опрашивать Deribit.

### Тесты

1. Установить зависимости (если ещё не установлены):

   ```bash
   pip install -r requirements.txt
   ```

2. Запустить тесты:

   ```bash
   pytest
   ```

В тестах используется `sqlite+aiosqlite` в памяти и переопределение зависимостей FastAPI, чтобы не затрагивать реальную PostgreSQL.

### Эндпоинты API

Все методы — `GET`, обязательный query-параметр `ticker`.

- `GET /prices` — все сохранённые данные по валюте.
- `GET /prices/latest` — последняя цена валюты.
- `GET /prices/by_date` — цены валюты с фильтром по дате:
  - `ticker` — тикер (например, `btc_usd`).
  - `from_ts` — начало интервала (Unix timestamp, сек).
  - `to_ts` — конец интервала (Unix timestamp, сек).

### Design decisions (кратко)

- **FastAPI + async стек** — удобная работа с асинхронным I/O, простая валидация и документация API.
- **PostgreSQL + SQLAlchemy** — надёжная реляционная БД и гибкий ORM-слой.
- **Celery + beat** — стандартное решение для фоновых и периодических задач.
- **aiohttp** — асинхронный HTTP-клиент для интеграции с Deribit, позволяет не блокировать event loop.
- **Автоматическое создание таблиц на старте** — упрощает запуск тестового задания; в реальном проекте вместо этого использовались бы миграции Alembic.
