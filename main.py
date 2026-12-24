import sqlite3
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="AI Log Triage Service", version="1.1.0")
DB_NAME = "logs.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS log_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name TEXT NOT NULL,
                severity TEXT NOT NULL,
                category TEXT NOT NULL,
                recommendation TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )

init_db()

class LogRequest(BaseModel):
    service_name: str = Field(..., min_length=1, example="checkout-service")
    log_text: str = Field(..., min_length=3, example="ConnectionTimeoutError: DB pool exhausted")

class AnalysisResponse(BaseModel):
    id: int
    service_name: str
    severity: str
    category: str
    recommendation: str
    timestamp: str

def analyze_log_heuristic(log_text: str) -> tuple[str, str, str]:
    text = log_text.lower()
    if "timeout" in text or "connection" in text:
        return (
            "HIGH",
            "Network / Database Timeout",
            "Проверьте доступность БД, лимиты пула соединений и сетевые таймауты.",
        )
    if "nullpointer" in text or "nonetype" in text or "keyerror" in text:
        return (
            "MEDIUM",
            "Application Logic / Data Contract",
            "Проверьте валидацию входного JSON и наличие обязательных полей в ответе API.",
        )
    if "401" in text or "403" in text or "unauthorized" in text:
        return (
            "MEDIUM",
            "Auth / Permissions",
            "Проверьте актуальность токена авторизации и права сервисного аккаунта.",
        )
    return (
        "LOW",
        "General Runtime Issue",
        "Изучите полный стектрейс и воспроизведите запрос в изолированном окружении.",
    )

@app.get("/", response_class=HTMLResponse)
def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/api/analyze", response_model=AnalysisResponse)
def analyze_log(payload: LogRequest):
    if not payload.log_text.strip():
        raise HTTPException(status_code=400, detail="Текст лога не может быть пустым")

    severity, category, recommendation = analyze_log_heuristic(payload.log_text)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute(
            """
            INSERT INTO log_history (service_name, severity, category, recommendation, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (payload.service_name, severity, category, recommendation, timestamp),
        )
        record_id = cursor.lastrowid

    return {
        "id": record_id,
        "service_name": payload.service_name,
        "severity": severity,
        "category": category,
        "recommendation": recommendation,
        "timestamp": timestamp,
    }

@app.get("/api/history")
def get_history(limit: int = 10):
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM log_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        items = [dict(row) for row in rows]
    return {"count": len(items), "items": items}
