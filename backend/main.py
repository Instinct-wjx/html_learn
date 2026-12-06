import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypinyin import Style, lazy_pinyin
from snownlp import SnowNLP

from storage import get_history, init_db, save_record

load_dotenv(Path(__file__).with_name(".env"))
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
)

init_db()

profile = {
    "heroTitle": "关于我（来自后端）",  # → 临时加的标记，验证完删掉
    "heroSubtitle": "项目，创意，灵感，心得，我的作品",
    "featuredWork": {
        "kicker": "作品",
        "title": "文字实验室",
        "copy": "拼音和情绪，挖掘中文里的细节",
        "linkLabel": "打开作品",
    },
    "identity": {
        "motto": "已识乾坤大，尤怜草木青",
        "learning": "零到全栈",
    },
}


class AnalyzeRequest(BaseModel):
    text: str


def get_session_id(request: Request, response: Response) -> str:
    session_id = request.cookies.get("session_id")
    if not session_id:
        session_id = uuid.uuid4().hex
        response.set_cookie(
            "session_id",
            session_id,
            max_age=30 * 24 * 60 * 60,
            httponly=True,
            samesite="lax",
        )
    return session_id


def score_label(score: float) -> str:
    if score >= 0.6:
        return "偏积极"
    if score <= 0.4:
        return "偏消极"
    return "中性"


@app.get("/api/profile")
def get_profile():
    return profile


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest, request: Request, response: Response):
    session_id = get_session_id(request, response)
    text = req.text
    score = round(SnowNLP(text).sentiments, 2)

    result = {
        "text": text,
        "score": score,
        "label": score_label(score),
        "pinyin": " ".join(lazy_pinyin(text, style=Style.TONE)),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    save_record(result, session_id)
    return result


@app.get("/api/history")
def history(request: Request, response: Response, limit: int = 10):
    session_id = get_session_id(request, response)
    return get_history(session_id, limit)
