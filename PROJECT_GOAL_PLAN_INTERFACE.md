# ATHI Frontend 점검 / GOAL / PLAN / 인터페이스 문서

## 1) 현재 프로젝트 점검 결과

### 현재 상태 요약
- 현재 앱은 Figma 기반 UI + 목업 데이터 중심 구조입니다.
- 백엔드 API 호출 코드는 아직 없습니다. (`fetch`, `axios` 미사용)
- 데이터는 `localStorage` + `src/app/data/mockPrograms.ts`에 의존합니다.
- `nginx`, `Dockerfile`, `docker-compose` 관련 파일은 아직 없습니다.
- 프로덕션 빌드(`npm run build`)는 정상 통과했습니다.

### 구조 점검
- 페이지 라우팅: `/`, `/results`, `/chat/:programId`, `/mypage`
- 핵심 페이지:
  - `src/app/pages/MainPage.tsx`: 필터 입력/저장
  - `src/app/pages/ResultsPage.tsx`: 추천 목록/상세 확장/액션 버튼
  - `src/app/pages/ChatPage.tsx`: 목업 챗봇
  - `src/app/pages/MyPage.tsx`: 최근 본 정책

### 기능/품질 관점 확인 사항
- README에는 `/result`로 표기되어 있으나 실제 라우트는 `/results`입니다. (문서-코드 불일치)
- `filterPrograms()`는 현재 나이/관심분야만 필터링하며 지역 필터는 미적용입니다.
- 버튼 액션 대부분은 화면 전환/웹API(window.open, TTS, STT)이며 서버 요청은 없습니다.

---

## 2) GOAL

### Product Goal
- 필터 기반 입력(성별/생년월일/지역/관심분야)을 받아 사용자 맞춤 지원금을 추천하고, 상세 정보/상담까지 일관된 흐름으로 제공하는 프론트엔드를 완성한다.

### Engineering Goal
- 현재 목업 중심 코드를 API 연동 가능 구조로 전환한다.
- `nginx + docker-compose` 배포를 고려해 URL/환경 변수 관리를 코드에서 분리한다.
- 버튼 액션을 "UI 전용"과 "API 요청 트리거"로 명확히 분리해 유지보수성을 높인다.

---

## 3) PLAN (docker-compose 즉시 연동 가능 구조 포함)

## Phase 1. API/환경설정 기반 구조 도입
- `src/config/env.ts`: 런타임 환경 변수 스키마 + 기본값
- `.env.example` 추가 (실제 `.env`는 git 제외)
- `src/lib/http/client.ts`: 공통 HTTP 클라이언트 (baseURL, timeout, 에러 처리)
- `src/app/api/programs.ts`: 지원금 관련 API 함수 모듈

권장 환경 변수:
- `VITE_API_BASE_URL` (예: `http://localhost:8080`)
- `VITE_API_TIMEOUT_MS` (예: `10000`)

## Phase 2. 페이지 기능 전환 (mock -> api)
- `MainPage`의 "지원금 추천 받기" 버튼:
  - URL Query(`gender`,`birthDate`,`region`,`interest`) 생성 후 `/results`로 이동
- `ResultsPage`:
  - 초기 렌더 시 URL Query를 해석해 추천 목록 API 호출
  - "자세히 보기" 확장 시 필요 시 상세 API 호출(지연 로딩 가능)
- `ChatPage`:
  - 챗봇 API 호출 + `sessionId` 기반 문맥 유지

## Phase 3. 버튼 액션 정리 및 요청 기준 확정
- 서버 연동 버튼과 클라이언트 전용 버튼을 명시적으로 분리
- API 버튼에는 로딩/에러/재시도 UX 추가
- 접근성/중복 클릭 방지 처리(`disabled`, in-flight guard) 적용

## Phase 4. 배포 준비 (코드 기준 선반영)
- 절대 URL 하드코딩 금지, 모든 API URL은 env 기반으로 통일
- 정적 빌드 산출물 기준 Nginx 서빙 전제 유지
- 추후 `docker-compose`에서 `VITE_API_BASE_URL` 주입만으로 연결 가능하도록 유지

---

## 4) 버튼별 API 요청 전환 대상 정의

### API 요청으로 전환할 버튼 (핵심)
1. `MainPage` - `지원금 추천 받기`
- 현재: `localStorage` 저장 후 `/results` 이동
- 전환: `POST /api/programs/recommend` 요청 트리거

2. `ResultsPage` - `자세히 보기` (옵션)
- 현재: 목업 데이터 확장 표시
- 전환안 A: 목록 응답에 상세 포함 시 API 호출 없음
- 전환안 B: 상세 분리 시 `GET /api/programs/:id` 호출

3. `ChatPage` - `전송` 버튼
- 현재: 프론트 내부 규칙 엔진 응답
- 전환: `POST /api/chat` 또는 `POST /api/programs/:id/chat`

### API 요청이 불필요한 버튼
- 섹션 토글/선택 버튼(성별/지역/관심분야 선택): 로컬 상태 UI 액션
- `수정`, `상담하기`, 뒤로가기: 라우팅 액션
- `전화 문의`, `신청하러 가기`: 외부 링크 액션
- `내용 읽어주기`, 음성 입력: 브라우저 Web Speech API 액션

---

## 5) 컴포넌트/모듈 인터페이스 문서

## 5.1 Domain 타입

```ts
export type Gender = "남성" | "여성";
export type Interest = "일자리" | "주거" | "의료" | "돌봄" | "교육" | "문화";

export interface UserFilterInput {
  gender: Gender;
  birthDate: string; // YYYY-MM-DD
  region: string;
  interest: Interest;
}

export interface ProgramSummary {
  id: string;
  name: string;
  description: string;
  keywords: string[];
  reason: string;
  status: "available" | "closed";
  recommended: boolean;
  organization: string;
  maxAmount: string;
  contact: string;
}

export interface ProgramDetail extends ProgramSummary {
  targetAge: string;
  targetRegion: string;
  category: string;
  website: string;
  reason: string;
  howToApply: {
    where: string;
    how: string;
    deadline: string;
  };
  requiredDocuments: string[];
  eligibilityCriteria: string[];
}
```

## 5.2 API 모듈 인터페이스

```ts
export interface RecommendProgramsRequest {
  filter: UserFilterInput;
}

export interface RecommendProgramsResponse {
  programs: ProgramSummary[];
}

export interface GetProgramDetailResponse {
  program: ProgramDetail;
}

export interface ChatRequest {
  programId: string;
  message: string;
  sessionId?: string;
}

export interface ChatResponse {
  answer: string;
  references?: string[];
  sessionId?: string;
}

export interface ProgramsApi {
  recommend(req: RecommendProgramsRequest): Promise<RecommendProgramsResponse>;
  getDetail(programId: string): Promise<GetProgramDetailResponse>;
  chat(req: ChatRequest): Promise<ChatResponse>;
}
```

## 5.3 환경설정 모듈 인터페이스

```ts
export interface AppEnv {
  apiBaseUrl: string;
  apiTimeoutMs: number;
}

export function getEnv(): AppEnv;
```

규칙:
- API 모듈은 `getEnv().apiBaseUrl`만 사용해 endpoint 구성
- 페이지 컴포넌트에서 직접 `import.meta.env` 접근 금지 (config 계층으로 단일화)

## 5.4 페이지 컴포넌트 계약(Props/State/Event)

### MainPage
- 책임: 사용자 필터 입력, 유효성 검사, 추천 요청 시작
- 입력: 없음(라우트 엔트리)
- 출력 이벤트:
  - `onSubmitFilter(filter: UserFilterInput)` -> URL Query 생성 후 `/results` 라우팅
- 전이:
  - 유효 입력: `/results?gender=...&birthDate=...&region=...&interest=...`
  - 유효성 실패: 제출 차단

### ResultsPage
- 책임: 추천 목록 렌더링, 상세 확장, 상담 이동
- 필요 데이터:
  - `programs: ProgramSummary[]` (query 기반 추천 조회 결과)
- 출력 이벤트:
  - `onExpand(programId)` -> 필요 시 상세 조회 API
  - `onChat(programId)` -> `/chat/:programId`

### ChatPage
- 책임: 프로그램 컨텍스트 채팅
- 입력:
  - `programId` (route param)
- 출력 이벤트:
  - `onSend(message, sessionId)` -> chat API
  - 응답의 `sessionId`를 세션 저장소에 반영

### MyPage
- 책임: 최근 본 정책 조회/정리 (현재 로컬 기준)
- 향후 확장:
  - 서버 사용자 계정 도입 시 `GET /api/users/me/recent-programs`로 전환 가능

## 5.5 공통 UI 인터페이스

`src/app/components/ui/button.tsx`:
- `Button`은 디자인 시스템 공통 버튼으로 유지
- 비즈니스 로직은 페이지/컨테이너 레벨에서 주입
- 권장 Props 사용:
  - `disabled` (in-flight 중복 요청 방지)
  - `variant`, `size` (UI 일관성)

---

## 6) 바로 다음 구현 우선순위

1. `.env.example`, `src/config/env.ts`, `src/lib/http/client.ts`, `src/app/api/programs.ts` 생성
2. `MainPage`의 제출 버튼을 query 라우팅(`/results?...`)으로 전환
3. `ResultsPage`를 query 기반 `recommend` API 렌더링으로 전환
4. `README` 라우트 표기(`/results`)와 실제 코드 일치화

