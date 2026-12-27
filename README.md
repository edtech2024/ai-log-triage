# AI Log Triage Service

Микросервис для первичной диагностики логов ошибок и падений автотестов с веб-интерфейсом и сохранением истории в SQLite.

## Стек и возможности
- **Backend:** Python 3.11, FastAPI, Pydantic v2
- **База данных:** SQLite (SQL-запросы на создание таблиц, вставку и выборку истории)
- **Frontend:** HTML / CSS / Vanilla JS (Fetch API)
- **Тестирование и CI:** Pytest, GitHub Actions (автоматический прогон тестов при пуше)
- **AI-Augmented Development:** настроены правила и контекст для кодинг-агентов в `skills.md`

## Быстрый запуск
```bash
pip install -r requirements.txt
pytest -v
uvicorn main:app --reload
```
После запуска веб-интерфейс доступен по адресу http://127.0.0.1:8000, интерактивная документация Swagger — на http://127.0.0.1:8000/docs.

