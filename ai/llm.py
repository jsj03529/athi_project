# /ai/llm.py

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

#api키 불러오기
load_dotenv()

def get_gemini_model():

    #gemini LLM 모델을 초기화해서 반환하는 함수

    # 환경변수에서 키가 잘 불러와졌는지 확인 (디버깅용)
    if not os.getenv("GOOGLE_API_KEY"):
         raise ValueError("GOOGLE_API_KEY가 설정되지 않았습니다. .env 파일을 확인해주세요!")

    # LangChain에 Gemini 모델 연동하기
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0.2,
        # LangChain 버전 호환성을 위한 안전장치
        convert_system_message_to_human=True 
    )
    return llm

# --- 테스트용 실행 코드 ---
if __name__ == "__main__":
    print("Gemini 모델을 불러오는 중...")
    my_llm = get_gemini_model()
    
    response = my_llm.invoke("안녕? 넌 누구야? 한 줄로 대답해줘.")
    print("Gemini의 대답:", response.content)
