# IPZA 백엔드

FastAPI 앱은 PostgreSQL의 `schedule_events` 테이블에서 월별 일정을 조회합니다. `GET /health`는 서버 상태만 확인하며 데이터베이스 연결을 검사하지 않습니다.

## 로컬 실행 (PowerShell)

프로젝트 루트에서 실행합니다. 이 작업 공간에는 Git에서 제외된 `backend/.env`가 생성되어 있습니다. 새 환경에서는 `.env.example`을 `.env`로 복사하고 `POSTGRES_PASSWORD`와 `DATABASE_URL`의 비밀번호를 같은 값으로 바꾸세요.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
docker compose up -d --wait
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

앱과 Alembic은 `backend/.env`의 `DATABASE_URL`을 읽습니다. 이미 설정된 운영체제 환경변수가 있으면 그 값이 우선합니다. `.env`는 Git에서 제외되며 실제 비밀번호를 커밋하지 마세요. Docker Compose는 PostgreSQL을 `127.0.0.1:55432`에 열고 데이터 볼륨을 유지합니다. DB를 멈출 때는 `docker compose down`, 다시 시작할 때는 `docker compose up -d --wait`를 실행합니다.

- 상태 확인: http://127.0.0.1:8000/health → `{"status":"ok"}`
- 월별 일정: http://127.0.0.1:8000/api/schedule?year=2026&month=11 → 일정 배열 또는 `[]`
- API 문서: http://127.0.0.1:8000/docs

월별 조회는 `year`와 1~12 사이의 `month`가 필요합니다. 결과는 날짜와 ID 순서이며 각 항목에 `id`, `date`(YYYY-MM-DD), `title`이 들어갑니다. 초기 마이그레이션은 `migrations/versions/`에 있습니다. 모델을 변경할 때는 새 마이그레이션을 작성하고 검토한 뒤 `alembic upgrade head`로 적용하세요.

## 프론트엔드 달력 연결

`frontend/src/components/YearCalendar.astro`는 화면을 열거나 달을 바꿀 때 월별 일정 API를 호출합니다. `backend/.env`의 `CORS_ORIGINS`에 프론트엔드 주소를, `frontend/.env`의 `PUBLIC_API_BASE_URL`에 백엔드 주소를 설정하세요. 예시 값은 각각의 `.env.example`에 있습니다. 실제 배포 주소가 정해지면 두 값을 해당 주소로 변경해야 합니다.

백엔드를 실행한 상태에서 다른 PowerShell 창에서 다음을 실행하고 http://127.0.0.1:4321/schedule/ 을 확인하세요.

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

DB에 해당 월의 일정이 없으면 달력 아래에 빈 일정 안내가 표시됩니다. 현재는 일정 조회만 가능하며, 관리자용 일정 등록·수정·삭제 기능은 아직 없습니다.
