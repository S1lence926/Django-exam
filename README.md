# StudyHub — онлайн-платформа для курсов

Django-приложение для образовательной платформы: каталог курсов с поиском и фильтрами,
уроки, запись на курсы, личный кабинет с прогрессом, статистика и админ-панель.

## Возможности

- Каталог опубликованных курсов: поиск, фильтр по категории и уровню, сортировка, пагинация.
- Карточка курса: описание, программа уроков, запись на курс (POST, без дублей).
- Личный кабинет: прогресс по курсам, статусы записей, свои курсы.
- Авторы могут создавать, редактировать и удалять свои курсы и уроки.
- Статистика доступна авторам курсов и администраторам.
- Админ-панель `/manage/` и стандартная админка Django `/admin/`.
- Прогресс 100% автоматически переводит запись в статус «Завершена».
- Тёмная шапка, адаптивный дизайн, favicon, meta description.
- Production-конфиг: PostgreSQL через `DATABASE_URL`, WhiteNoise для статики, gunicorn.

## Демо-доступы

| Роль | Логин | Пароль |
|---|---|---|
| Администратор | `admin` | `admin123` |
| Администратор (seed) | `examadmin` | `exam123` |
| Студент 1 | `student1` | `exam123` |
| Студент 2 | `student2` | `exam123` |

Админка: `http://127.0.0.1:8000/manage/` (кастомная панель) и `http://127.0.0.1:8000/admin/`
(стандартная Django Admin). Аккаунт `admin` создаётся миграцией `courses.0002_admin_account`;
логин/пароль можно переопределить переменными `DJANGO_ADMIN_USERNAME`, `DJANGO_ADMIN_PASSWORD`,
`DJANGO_ADMIN_EMAIL` до первого `migrate`.

## Локальный запуск

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:USE_SQLITE="1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Откройте `http://127.0.0.1:8000/`.

## PostgreSQL

Без `USE_SQLITE=1` используется PostgreSQL. Параметры задаются через `POSTGRES_DB`,
`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` или одной строкой
`DATABASE_URL`, например `postgres://user:password@host:5432/django_exam`.

## Деплой на Render

Репозиторий содержит всё для деплоя в один клик:

- `render.yaml` — Blueprint с веб-сервисом и бесплатной PostgreSQL.
- `build.sh` — установка зависимостей, `collectstatic`, `migrate`, `seed_demo`.
- `Procfile` — команда запуска gunicorn.
- `requirements.txt` — Django, psycopg, gunicorn, whitenoise, dj-database-url.

Через панель Render:

1. Откройте `https://dashboard.render.com/` → **New +** → **Blueprint**.
2. Выберите репозиторий `S1lence926/Django-exam` и ветку с изменениями.
3. Render применит `render.yaml`, создаст базу и веб-сервис.
4. После деплоя сайт будет доступен по адресу `https://<service>.onrender.com`.

Или вручную как Web Service:

- Runtime: Python 3.13
- Build Command: `./build.sh`
- Start Command: `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- Environment:
  - `DJANGO_DEBUG=0`
  - `DJANGO_SECRET_KEY` — случайная строка
  - `DATABASE_URL` — Connection String из Render PostgreSQL
  - `PYTHON_VERSION=3.13.0`

Render автоматически задаёт `RENDER_EXTERNAL_HOSTNAME`; нужные `ALLOWED_HOSTS` и
`CSRF_TRUSTED_ORIGINS` добавляются в `config/settings.py`.

### Про Vercel

Django-сайту с базой данных Vercel-серверлес не подходит без внешнего PostgreSQL (например,
Neon): SQLite на Vercel доступен только на чтение. Поэтому основной и готовый вариант для
этого проекта — Render. При необходимости можно подключить Neon (`DATABASE_URL`) и
использовать Vercel Python runtime, но потребуется отдельная конфигурация миграций.

## Переменные окружения

| Переменная | Назначение |
|---|---|
| `DJANGO_SECRET_KEY` | секретный ключ Django |
| `DJANGO_DEBUG` | `1` — dev, `0` — production |
| `DJANGO_ALLOWED_HOSTS` | хосты через запятую |
| `DATABASE_URL` | строка подключения PostgreSQL |
| `USE_SQLITE=1` | локальная SQLite-база |
| `DJANGO_ADMIN_USERNAME` | логин создаваемого админа (по умолчанию `admin`) |
| `DJANGO_ADMIN_PASSWORD` | пароль создаваемого админа (по умолчанию `admin123`) |

## Тесты

```powershell
$env:USE_SQLITE="1"
.\.venv\Scripts\python.exe manage.py test
```
