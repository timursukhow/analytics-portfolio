# Analytics Portfolio

Небольшой портфолио-репозиторий: подход к аналитике данных, интеграции с внешними API и инженерные практики. Основной пример — мобильная игра на **синтетических** данных; отдельный модуль — реальная интеграция с публичным API **Wildberries** (без токенов и бизнес-данных).

![Превью дашборда](docs/dashboard.png)

*Превью Streamlit-дашборда — отрисовано из реальных результатов SQL-запросов на синтетических данных (`make preview`).*

## Что демонстрирует

| Блок | Файлы | Навыки |
|---|---|---|
| **ETL-пайплайн** | [`etl/`](etl/) | `requests` + retry/backoff, валидация через `pydantic`, загрузка в SQLite |
| **Аналитические SQL** | [`sql/`](sql/) | когортный retention (D1/D7), воронка конверсии, ARPU по сегментам (оконные/CTE/агрегаты) |
| **Streamlit-дашборд** | [`dashboard/`](dashboard/) | интерактивные метрики и графики (`pandas` + `plotly`) |
| **LLM anti-hallucination** | [`llm/`](llm/) | валидатор: каждое число/дата в ответе LLM сверяется с источником |
| **Интеграция с маркетплейсом** | [`marketplace/`](marketplace/) | клиент к публичному API Wildberries: HTTP с retry/backoff, парсинг, pydantic-валидация |

## Стек
Python 3.11 · pandas · pydantic · requests · SQL (SQLite/PostgreSQL) · Streamlit · plotly · pytest

## Быстрый старт
```bash
pip install -r requirements.txt
make data        # сгенерировать синтетическую БД data/game.db
make test        # прогнать тесты
make dashboard   # открыть Streamlit-дашборд
```
Аналитические запросы — в [`sql/`](sql/), запускаются на `data/game.db`.

## Структура
```
data/       генератор синтетических данных (players/sessions/missions/revenue)
etl/        fetch → validate (pydantic) → load (SQLite)
sql/        3 аналитических запроса с комментариями
dashboard/  Streamlit-приложение поверх game.db
llm/        валидатор ответов LLM против источника
tests/      pytest
```

## Заметки
- Данные генерируются локально, в репозиторий не коммитятся (`.gitignore`).
- SQL написан под демо-БД SQLite; отличия для PostgreSQL отмечены в комментариях.

