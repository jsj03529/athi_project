import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from prompt import get_list_prompt, GrantListResponse
from search import get_context_by_filters

load_dotenv()

def get_gemini_model():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY가 없습니다!")
    
    # 모델 설정
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.1,
        google_api_key=api_key
    )

def get_final_recommendations(age, gender, job, region):
    print(f"\n📡 1단계: 정보 수집 중...")
    search_context = get_context_by_filters(age, gender, job, region)
    
    #실제 참고 데이터 원형
    print("-" * 30)
    print("🔍 [Tavily 검색 원본 데이터]:")
    print(search_context[:500] + "..." if search_context else "검색 결과 없음")
    print("-" * 30)

    if not search_context:
        return GrantListResponse(grants=[])

    # 2. 모델 및 프롬프트 준비
    llm = get_gemini_model()
    prompt_template = get_list_prompt()
    
    # 3. 구조화된 출력 설정
    structured_llm = llm.with_structured_output(GrantListResponse)
    
    # 4. 분석 실행 (체인 방식이 아닌 직접 invoke 호출로 더 명확하게 전달)
    print(f"🧠 2단계: Gemini 분석 중...")
    user_filter_str = f"나이대: {age}, 성별: {gender}, 직업: {job}, 거주지: {region}"
    
    formatted_prompt = prompt_template.format(
        user_filters=user_filter_str, 
        context=search_context
    )
    
    try:
        response = structured_llm.invoke(formatted_prompt)
        return response
    except Exception as e:
        print(f"❌ Gemini 분석 중 오류 발생: {e}")
        return GrantListResponse(grants=[])

# --- 테스트 실행 ---
if __name__ == "__main__":
    USER_AGE, USER_GENDER, USER_JOB, USER_REGION = "35세", "남성", "직장인", "강원특별자치도"

    print(f"=== {USER_REGION} {USER_AGE} 맞춤 지원금 검색 시작 ===")
    final_result = get_final_recommendations(USER_AGE, USER_GENDER, USER_JOB, USER_REGION)

    print("\n✅ 분석 완료! 프론트엔드로 전달할 데이터:")
    print(final_result.model_dump_json(indent=2))