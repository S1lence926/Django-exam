# StudyHub — платформа онлайн-курсов

Django-проект для экзаменационного задания. Реализованы каталог курсов, уроки, запись на обучение,
личный кабинет, обновление прогресса, поиск, фильтрация, сортировка, статистика и административная панель.

## Запуск

```powershell
pip install -r requirements.txt
$env:USE_SQLITE="1"
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Проект доступен по адресу `http://127.0.0.1:8000/`.

## Тестовые аккаунты

- Администратор: `examadmin` / `exam123`
- Пользователь 1: `student1` / `exam123`
- Пользователь 2: `student2` / `exam123`

Администрирование: `http://127.0.0.1:8000/admin/`.

## PostgreSQL

Основная конфигурация в `config/settings.py` использует PostgreSQL. Параметры задаются переменными
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` и `POSTGRES_PORT`.

Перед запуском с PostgreSQL не задавайте `USE_SQLITE=1`, создайте базу `django_exam` и выполните:

```powershell
python manage.py migrate
python manage.py seed_demo
```
