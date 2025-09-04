# graphdb-career-matcher

그래프 데이터베이스(Neo4j)를 활용하여 IT 기술 스택과 직무 간의 관계를 모델링하고,
사용자에게 맞춤형 기술 및 커리어 추천을 제공하는 API 프로젝트입니다.
CSV/JSON 기반 데이터 적재, RESTful 엔드포인트, 확장 가능한 추천 로직을 지원하며
데이터 분석, 경력 개발, 인재 매칭 등 다양한 분야에 활용할 수 있습니다.

# Tech Recommendation API 데이터 적재 및 실행 가이드

## 1. 환경 준비

### 1-1. Python 가상환경 생성 (macOS/zsh)
```zsh
python3 -m venv .venv
source .venv/bin/activate
```

### 1-2. 필수 패키지 설치
```zsh
pip install neo4j fastapi uvicorn pydantic
```

### 1-3. 환경 변수 설정
```zsh
export NEO4J_URI=bolt://localhost:7687
export NEO4J_USER=neo4j
export NEO4J_PASSWORD=password
```

## 2. Neo4j 실행

- 도커로 빠르게 실행:
```zsh
docker run --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password -d neo4j:latest
```
- Neo4j 브라우저: http://localhost:7474 (ID: neo4j / PW: password)

<img width="3416" height="1886" alt="image" src="https://github.com/user-attachments/assets/52dfd0f4-5d4d-4c92-b8f7-0201624a4e12" />

## 3. 샘플 데이터 적재

- `load_data.py`는 별도의 데이터 적재/백업/마이그레이션 용도로 사용할 수 있습니다.
- 예시:
  ```zsh
  python3 load_data.py
  ```
- 정상 메시지: `{'message': '🎯 CSV/JSON로부터 데이터 적재 완료'}`
- 데이터 파일 위치:
  - data/technologies.csv
  - data/relations.csv
  - data/resources.csv
  - data/jobs.json

> ⚠️ 주의: main.py를 실행하면 기존 Neo4j 데이터가 모두 삭제되고 코드에 정의된 샘플 데이터로 초기화됩니다. 즉, load_data.py로 적재한 데이터는 main.py 실행 시 덮어써집니다. 실제 서비스/테스트에서는 둘 중 하나만 사용하세요.

## 4. API 서버 실행

- 두 가지 방법 중 하나를 선택하세요:

### 4-1. uvicorn으로 실행 (개발/Hot Reload)
```zsh
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```
- 문서: http://localhost:8000/docs
- 샘플 테스트: http://localhost:8000/test

### 4-2. python3 main.py로 직접 실행 (간편/단일 파일)
```zsh
python3 main.py
```
- 콘솔에 API 문서/테스트 경로 안내가 출력됩니다.
- FastAPI 서버가 직접 실행되며, uvicorn과 동일하게 동작합니다.

## 5. 데이터 적재/초기화 방법

- 두 가지 방식이 있습니다. 상황에 따라 선택하세요:

### 5-1. CSV/JSON 파일로 직접 적재 (load_data.py)
- 데이터 파일을 기반으로 Neo4j에 적재합니다.
- 기존 데이터가 모두 삭제되고 새로 적재됩니다.
- 명령어:
  ```zsh
  python load_data.py
  ```
- 특징: 파일 기반으로 빠르게 대량 적재, 커스텀/외부 데이터 활용에 적합

### 5-2. API의 /setup 엔드포인트로 초기화
- main.py의 `/setup` 엔드포인트를 호출하면 코드에 정의된 쿼리로 초기화됩니다.
- 기존 데이터가 모두 삭제되고 코드에 하드코딩된 샘플 데이터가 적재됩니다.
- 명령어:
  ```zsh
  curl -X POST http://localhost:8000/setup
  ```
- 특징: 코드 버전의 샘플/테스트 데이터로 빠르게 초기화, API 기반 자동화에 적합

#### ⚠️ 주의
- 두 방법 모두 기존 데이터를 삭제하고 새로 적재합니다. (idempotent)
- load_data.py와 /setup의 데이터 구조/내용이 다를 수 있으니 목적에 따라 선택하세요.
- 둘 중 하나만 사용해도 충분하며, 둘 다 실행하면 마지막 실행된 쪽의 데이터만 남습니다.

  <img width="1682" height="944" alt="image" src="https://github.com/user-attachments/assets/d52400ca-8cf9-4309-879d-437721530f03" />


## 6. 문제 해결
- Neo4j 접속 오류: 도커 로그 확인 (`docker logs neo4j`)
- 패키지 설치 오류: 반드시 가상환경(.venv)에서 설치
- API 오류: 서버 로그 및 환경변수 확인

## 7. 확장/커스터마이즈
- CSV/JSON 파일에 기술/직무/관계/리소스 자유롭게 추가 가능
- `load_data.py`를 직접 수정해 데이터 구조/관계 확장 가능
- API 엔드포인트 및 추천 로직 커스터마이즈 가능

## 8. API 테스트 방법

### 8-1. test_client.py로 자동 테스트
- `test_client.py`는 주요 API 엔드포인트를 자동으로 호출해 결과를 확인하는 스크립트입니다.
- 실행 전, `requests` 패키지가 설치되어 있어야 합니다:
  ```zsh
  pip install requests
  ```
- 실행 방법:
  ```zsh
  python3 test_client.py
  ```
- 주요 테스트 내용:
  - /setup: 데이터 초기화
  - /technologies: 기술 목록 조회
  - /recommend/technologies: 기술 추천
  - /recommend/jobs: 직무 추천
  - /graph/stats: 그래프 통계
- 정상 동작 시, 각 API의 응답 결과가 콘솔에 출력됩니다.
- 커스텀 테스트를 위해 test_client.py를 자유롭게 수정할 수 있습니다.

### 8-2. /docs(스웨거)에서 직접 테스트
- FastAPI는 자동으로 API 문서를 제공합니다.
- 브라우저에서 아래 주소로 접속:
  - http://localhost:8000/docs
- 주요 기능:
  - 모든 엔드포인트와 파라미터, 응답 예시 확인 가능
  - 직접 값을 입력해 API를 호출하고 결과를 실시간으로 확인
  - 개발/테스트/디버깅에 매우 유용
- 활용 팁:
  - /setup → POST로 데이터 초기화
  - /technologies, /recommend/* → GET/POST로 추천 결과 확인
  - 응답 구조와 에러 메시지도 바로 확인 가능

## 9. 주요 API 명세

### 9-1. /setup
- **메서드:** POST
- **설명:** Neo4j 데이터베이스를 코드에 정의된 샘플 데이터로 초기화
- **요청 예시:**
  ```zsh
  curl -X POST http://localhost:8000/setup
  ```
- **응답 예시:**
  ```json
  {"message": "초기화 완료"}
  ```

### 9-2. /technologies
- **메서드:** GET
- **설명:** 등록된 기술 목록 조회
- **요청 예시:**
  ```zsh
  curl http://localhost:8000/technologies
  ```
- **응답 예시:**
  ```json
  [
    {"name": "Python", "category": "Backend"},
    {"name": "React", "category": "Frontend"}
  ]
  ```

### 9-3. /recommend/technologies
- **메서드:** POST
- **설명:** 입력한 기술을 기반으로 연관 기술 추천
- **요청 예시:**
  ```zsh
  curl -X POST http://localhost:8000/recommend/technologies -H "Content-Type: application/json" -d '{"technologies": ["Python"]}'
  ```
- **파라미터:**
  - technologies: 추천 기준이 되는 기술 리스트 (예: ["Python", "React"])
- **응답 예시:**
  ```json
  [
    {"name": "Django", "category": "Backend"},
    {"name": "Flask", "category": "Backend"}
  ]
  ```

### 9-4. /recommend/jobs
- **메서드:** POST
- **설명:** 입력한 기술을 기반으로 적합한 직무 추천
- **요청 예시:**
  ```zsh
  curl -X POST http://localhost:8000/recommend/jobs -H "Content-Type: application/json" -d '{"technologies": ["React", "TypeScript"]}'
  ```
- **파라미터:**
  - technologies: 추천 기준이 되는 기술 리스트
- **응답 예시:**
  ```json
  [
    {"title": "Frontend Developer", "required_skills": ["React", "TypeScript"]}
  ]
  ```

### 9-5. /graph/stats
- **메서드:** GET
- **설명:** 그래프 내 노드/관계/기술/직무 통계 조회
- **요청 예시:**
  ```zsh
  curl http://localhost:8000/graph/stats
  ```
- **응답 예시:**
  ```json
  {"num_technologies": 10, "num_jobs": 5, "num_relations": 20}
  ```

### 9-6. /test
- **메서드:** GET
- **설명:** API 서버 정상 동작 확인용 샘플 엔드포인트
- **요청 예시:**
  ```zsh
  curl http://localhost:8000/test
  ```
- **응답 예시:**
  ```json
  {"message": "API 정상 동작"}
  ```
<img width="1310" height="708" alt="image" src="https://github.com/user-attachments/assets/9403c65d-dda2-40f9-9ec6-279ceed0d1a5" />

---
문의/확장 요청은 언제든 환영합니다!
