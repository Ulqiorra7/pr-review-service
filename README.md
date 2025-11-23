# PR Reviewer Assignment Service

Микросервис для автоматического назначения ревьюеров на Pull Request'ы.

## Функциональность

- Создание и управление командами
- Управление пользователями (активность)
- Автоматическое назначение ревьюеров на PR (до 2 активных ревьюеров из команды автора)
- Переназначение ревьюеров
- Получение списка PR по пользователю
- Идемпотентные операции мержа PR

## Технологии

- Python 3.9
- FastAPI
- PostgreSQL
- SQLAlchemy
- Docker & Docker Compose

## Быстрый старт

### Запуск сервиса

```bash
docker-compose up --build
```

### Заполнение тестовыми данными
```bash
	docker-compose exec db psql -U postgres -d pr_review_db -f /docker-entrypoint-initdb.d/seed_data.sql
```

## После запуска доступна интерактивная документация:

Swagger UI: http://localhost:8080/docs

