# /main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# 1. 코어 설정 및 DB 모델 불러오기
from core.config import settings
from db.session import engine, Base
from db import models  # 이 줄이 있어야 DB에 테이블이 생성됩니다!

# 2. [미래의 모습] API 라우터 모듈 불러오기
# 나중에 api/routes 폴더에 파일들을 만들면 주석을 해제할 겁니다.
# from api.routes import session, grants, chat

# FastAPI 앱 생성
app = FastAPI(
    title="청년 지원금 알리미 API",
    description="LLM 기반 맞춤형 지원 정책 추천 서비스",
    version="1.0.0"
)

# 서버 실행 시 DB 테이블 자동 생성
Base.metadata.create_all(bind=engine)

# CORS 설정 (프론트엔드 통신 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 악성 봇 차단 (Rate Limiter) 세팅
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ---------------------------------------------------------
# 🔗 API 라우터 조립 구역 (Controller 연결)
# ---------------------------------------------------------
# app.include_router(session.router, prefix="/api/sessions", tags=["세션 관리"])
# app.include_router(grants.router, prefix="/api/grants", tags=["지원금 검색"])
# app.include_router(chat.router, prefix="/api/chat", tags=["AI 채팅"])


# ---------------------------------------------------------
# 🛠️ 기본 테스트 및 헬스 체크용 엔드포인트
# ---------------------------------------------------------
@app.get("/")
@limiter.limit("5/minute")
async def root(request: Request):
    return {
        "message": "서버가 정상적으로 실행되었습니다! 🎉",
        "connected_db": settings.DB_NAME,
        "environment": "Development"
    }