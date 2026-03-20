from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from typing import List

#AI 답변 양식
class GrantItem(BaseModel):
    name: str = Field(description="지원금의 정확한 공식 명칭 (예: 노인 무릎인공관절 수술 지원)")
    url: str = Field(description="지원금 신청 또는 상세 정보를 볼 수 있는 공식 웹사이트 링크")

class GrantListResponse(BaseModel):
    grants: List[GrantItem] = Field(description="사용자 조건에 맞는 지원금 목록")


# 프롬프트 템플릿
def get_list_prompt():
    system_template = """당신은 정부 지원금 안내 전문가입니다.
[검색 결과]를 바탕으로 [사용자 필터 조건]에 조금이라도 도움이 될 만한 지원금이나 복지 혜택을 찾아내세요.
완벽하게 일치하지 않더라도 해당 연령대나 지역에서 신청 가능한 항목이라면 포함시키세요.

반드시 '지원금 이름'과 '공식 링크'를 포함한 JSON 형식으로만 대답하세요.

[사용자 필터 조건]: {user_filters}
[검색 결과]: {context}
"""
    return ChatPromptTemplate.from_messages([("system", system_template)])