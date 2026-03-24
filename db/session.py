# /db/session.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from core.config import settings

# 1. DB 연결 파이프라인 생성 (Engine)
# PostgreSQL과 통신하는 핵심 엔진입니다.
engine = create_engine(settings.DATABASE_URL)

# 2. DB 작업자(Session)를 찍어내는 공장
# autocommit=False: 우리가 원할 때만(commit 호출 시) DB에 반영하도록 안전장치 설정
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. 모든 DB 모델(테이블)이 상속받을 최상위 클래스
Base = declarative_base()

# 4. API 호출 시 사용할 DB 세션 의존성(Dependency) 함수
def get_db():
    """
    API 요청이 들어올 때마다 새로운 DB 세션을 열고,
    요청이 끝나면 안전하게 세션을 닫아주는(close) 역할을 합니다.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()