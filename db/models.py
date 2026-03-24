# /db/models.py

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship
from db.session import Base


class AnonymousSession(Base):
    __tablename__ = "anonymous_sessions"

    # 세션 ID (UUID를 문자열로 저장, Primary Key)
    session_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    ip_address = Column(String(45))  # IPv6 길이까지 고려한 45자
    created_at = Column(DateTime, default=datetime.utcnow)

    # [관계 설정] 1:N 관계 (세션 하나당 여러 개의 채팅 내역)
    chats = relationship("ChatHistory", back_populates="session", cascade="all, delete-orphan")


class ChatHistory(Base):
    __tablename__ = "chat_histories"

    # 채팅 고유 ID (Auto Increment)
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)

    # 어떤 세션(사용자)의 채팅인지 연결하는 Foreign Key
    session_id = Column(String(36), ForeignKey("anonymous_sessions.session_id"))

    # 'user' (사용자 질문) 또는 'ai' (LLM 응답) 구분
    role = Column(String(10), nullable=False)

    # 실제 채팅 내용
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # [관계 설정] N:1 관계
    session = relationship("AnonymousSession", back_populates="chats")