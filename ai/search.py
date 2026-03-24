import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

def get_context_by_filters(age, gender, job, region):
    api_key = os.getenv("TAVILY_API_KEY")
    tavily = TavilyClient(api_key=api_key)
    
    query = f"{region} {age} {gender} {job} 정부 지원금 혜택 2026"
    print(f"🔎 Tavily AI 검색 중: {query}")
    
    response = tavily.search(query=query, search_depth="advanced", max_results=5)
    
    search_results = []
    for result in response['results']:
        content = f"제목: {result['title']}\n링크: {result['url']}\n내용: {result['content']}\n"
        search_results.append(content)
        
    return "\n".join(search_results)