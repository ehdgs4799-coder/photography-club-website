# IPZA 백엔드

FastAPI 앱은 PostgreSQL에서 월별 일정, 활동 기록, 전시 게시물을 조회·관리합니다. `GET /health`는 서버 상태만 확인하며 데이터베이스 연결을 검사하지 않습니다.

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

앱과 Alembic은 `backend/.env`의 `DATABASE_URL`을 읽습니다. 이미 설정된 운영체제 환경변수가 있으면 그 값이 우선합니다. `.env`는 Git에서 제외되며 실제 비밀번호를 커밋하지 마세요. Docker Compose는 PostgreSQL을 `127.0.0.1:55432`에 열고 `postgres_data` 볼륨에 DB를 보관합니다. DB를 멈출 때는 `docker compose down`, 다시 시작할 때는 `docker compose up -d --wait`를 실행합니다. `docker compose down`과 프론트엔드·백엔드 서버 종료만으로 게시물과 일정은 지워지지 않습니다. `docker compose down -v`는 DB 볼륨을 삭제합니다. 업로드 파일은 Git에서 제외된 `backend/uploads/`에 별도로 남고, 샘플 사진은 `frontend/public/gallery/`에 있습니다.

- 상태 확인: http://127.0.0.1:8000/health → `{"status":"ok"}`
- 월별 일정: http://127.0.0.1:8000/api/schedule?year=2026&month=11 → 일정 배열 또는 `[]`
- API 문서: http://127.0.0.1:8000/docs

월별 조회는 `year`와 1~12 사이의 `month`가 필요합니다. 결과는 날짜와 ID 순서이며 각 항목에 `id`, `date`(YYYY-MM-DD), `title`이 들어갑니다. 일정·관리자 계정·전시·활동 기록 마이그레이션은 `migrations/versions/`에 있습니다. 모델을 변경할 때는 새 마이그레이션을 작성하고 검토한 뒤 `alembic upgrade head`로 적용하세요.

## 일정 관리

운영진은 http://127.0.0.1:4321/admin/schedule/ 에서 개인 아이디와 비밀번호로 로그인해 일정을 관리합니다. 이 작업 공간에는 기존 공유 토큰 값을 초기 비밀번호로 사용한 로컬 `admin` 계정이 있습니다. 초기 비밀번호는 Git에서 제외된 `backend/.env`의 `LOCAL_ADMIN_PASSWORD`에서 확인하고, 로그인 후 아래 명령으로 바꾸세요. 앱은 이 환경변수를 인증에 사용하지 않습니다.

새 환경에서 첫 계정을 만들거나 운영진 계정을 추가할 때는 마이그레이션을 실행한 뒤 다음 명령을 사용합니다. 비밀번호는 터미널에서 입력하며 명령 인자로 전달하지 않습니다.

```powershell
cd backend
.\.venv\Scripts\python -m scripts.create_admin admin
.\.venv\Scripts\python -m scripts.create_admin admin --reset-password
```

비밀번호 재설정은 해당 계정의 기존 로그인 세션을 모두 폐기합니다. 아이디는 영문·숫자·마침표·밑줄·하이픈 3~50자, 비밀번호는 12~1024자입니다. 로그인 세션은 8시간 후 만료되며 로그아웃하면 즉시 폐기됩니다. 브라우저 화면은 세션 토큰을 저장소에 기록하지 않아 새로고침하면 다시 로그인해야 합니다.

운영진마다 별도 아이디를 만들고, 담당자가 바뀌면 해당 계정을 비활성화하세요. 다음 명령은 DB에 접속할 수 있는 서버 터미널에서 실행합니다. 비활성화하면 기존 로그인 세션이 즉시 폐기되고 새 로그인도 막힙니다. 마지막 활성 계정은 비활성화할 수 없습니다. 재활성화할 때는 새 비밀번호를 터미널에서 입력해야 하며 이전 세션도 모두 폐기됩니다. 계정을 삭제하지 않으므로 게시물과 일정은 유지됩니다.

```powershell
cd backend
.\.venv\Scripts\python -m scripts.manage_admin list
.\.venv\Scripts\python -m scripts.manage_admin disable 운영진아이디
.\.venv\Scripts\python -m scripts.manage_admin enable 운영진아이디
```

계정 인수인계 순서는 새 담당자의 개인 계정을 생성하고 로그인 가능한지 확인한 다음, 이전 담당자의 계정을 비활성화하는 것입니다. 비밀번호 유출이 의심되면 `create_admin 아이디 --reset-password`로 비밀번호를 바꾸고 기존 세션을 폐기하세요. 비활성 계정의 비밀번호만 재설정해도 다시 활성화되지는 않습니다.

같은 아이디로 15분 안에 비밀번호를 5번 틀리면 1분 동안 로그인이 제한됩니다. 제한 중에는 `429`와 남은 초를 나타내는 `Retry-After` 헤더를 반환합니다. 성공적으로 로그인하면 실패 횟수가 초기화됩니다. 아이디는 해시해 DB에 기록하며 하루 이상 사용하지 않은 제한 기록은 다음 로그인 요청 때 정리합니다. 이 제한은 계정별 보조 보호입니다. 공개 배포 시에는 프록시·게이트웨이에서도 요청량 제한을 설정해야 합니다.

| 요청 | 기능 | 응답 |
| --- | --- | --- |
| `POST /api/admin/login` | 아이디·비밀번호 로그인 | `200`, 임시 세션 토큰 |
| `GET /api/admin/me` | 로그인 계정 확인 | `200`, 아이디 |
| `POST /api/admin/logout` | 현재 세션 폐기 | `204` |
| `POST /api/schedule` | 일정 등록 | `201`, 등록된 일정 |
| `PUT /api/schedule/{id}` | 날짜·제목 수정 | `200`, 수정된 일정 |
| `DELETE /api/schedule/{id}` | 일정 삭제 | `204` |

로그인 본문은 `{"username":"admin","password":"비밀번호"}`, 일정 등록·수정 본문은 `{"date":"2026-11-18","title":"정기 출사"}` 형태입니다. 제목은 공백을 제외하고 1~200자여야 합니다. 일정 쓰기와 로그아웃 요청에는 로그인 응답의 토큰을 `Authorization: Bearer <access_token>` 헤더로 보냅니다. 공개 월별 조회에는 로그인이 필요하지 않습니다.

계정 생성·목록 조회·비활성화·재활성화·비밀번호 변경은 서버의 CLI에서만 할 수 있습니다. 공개 배포 전에는 HTTPS를 적용하고 프록시·게이트웨이에서 로그인 요청량을 제한해야 합니다. 이 저장소의 인프라 코드는 사용자가 관리합니다.

## 동아리 소개 관리

운영진은 `http://127.0.0.1:4321/admin/about/`에서 동아리 활동 소개와 운영진 명단을 추가·수정·삭제하고 순서를 바꿀 수 있습니다. 두 목록은 각각 저장해야 공개 화면에 반영됩니다. 운영진 사진은 기존 사진 업로드 API를 사용하며 선택 사항입니다. 사용 중인 운영진 사진은 `/admin/photos/`에서도 삭제할 수 없고, 먼저 운영진 소개에서 사진을 제거하거나 해당 운영진을 삭제해야 합니다.

`GET /api/about/activities`, `GET /api/about/officers`는 공개 목록입니다. 로그인한 운영진은 `PUT /api/admin/about/activities`, `PUT /api/admin/about/officers`에 `{ "items": [...] }`를 보내 목록 전체를 저장합니다. 빈 배열을 저장하면 해당 공개 목록이 비워집니다. 새 DB에는 기존 코드의 자리표시자 데이터를 넣지 않습니다. 실제 정보를 등록하기 전까지 공개 소개 화면에는 빈 상태 안내가 표시됩니다. 소개와 운영진 화면은 Astro Node에서 요청 시 렌더링하므로 백엔드 API에 연결할 수 있어야 합니다.

## 프론트엔드 달력 연결

`frontend/src/components/YearCalendar.astro`는 화면을 열거나 달을 바꿀 때 월별 일정 API를 호출합니다. `backend/.env`의 `CORS_ORIGINS`에 프론트엔드 주소를, `frontend/.env`의 `PUBLIC_API_BASE_URL`에 백엔드 주소를 설정하세요. 예시 값은 각각의 `.env.example`에 있습니다. 실제 배포 주소가 정해지면 두 값을 해당 주소로 변경해야 합니다.

백엔드를 실행한 상태에서 다른 PowerShell 창에서 다음을 실행하고 http://127.0.0.1:4321/schedule/ 을 확인하세요.

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
```

DB에 해당 월의 일정이 없으면 달력 아래에 빈 일정 안내가 표시됩니다. 관리자 화면에서 등록한 일정은 공개 달력에도 표시됩니다.

## 전시 게시물 API

전시 게시물은 `exhibition_posts` → `exhibition_artists` → `exhibition_photos` 순서로 저장합니다. 작가와 사진은 요청 배열의 순서를 유지합니다. 새 게시물은 기본적으로 초안이며 `isPublished: true`로 저장한 게시물만 공개 API에 나타납니다.

| 요청 | 기능 |
| --- | --- |
| `GET /api/exhibitions` | 공개된 전시 목록 |
| `GET /api/exhibitions/{id}` | 공개된 전시 상세 |
| `GET /api/admin/exhibitions` | 초안을 포함한 전체 목록 |
| `GET /api/admin/exhibitions/{id}` | 초안을 포함한 상세 |
| `POST /api/admin/exhibitions` | 전시 등록 |
| `PUT /api/admin/exhibitions/{id}` | 전시와 작가·사진 묶음 전체 교체 |
| `DELETE /api/admin/exhibitions/{id}` | 전시 메타데이터 삭제 |

관리자 경로에는 로그인으로 받은 `Authorization: Bearer <access_token>` 헤더가 필요합니다. 등록·수정 본문 예시는 다음과 같습니다. `publishedAt`에는 시간대가 포함돼야 하고, 작가와 사진이 각각 한 개 이상 필요합니다.

```json
{
  "title": "정기 전시",
  "publishedAt": "2026-11-17T12:00:00+09:00",
  "summary": "전시 소개",
  "period": "2026.11.17–11.20",
  "venue": "교내 전시실",
  "isPublished": false,
  "artists": [
    {
      "cohort": "25기",
      "artist": "김하늘",
      "title": "비가 그친 오후",
      "photos": [
        { "src": "/gallery/example.jpg", "alt": "비가 그친 거리" }
      ]
    }
  ]
}
```

사진 주소는 `/gallery/`, `/media/` 경로 또는 HTTPS 주소를 받습니다. 게시물 삭제는 DB의 게시물·작가·사진 정보만 지우며 업로드한 파일은 자동 삭제하지 않습니다. 공개 전시 목록·상세와 홈의 최근 전시는 이 API를 사용합니다.

## 활동 기록 API

활동 기록은 `activity_posts` → `activity_photos` 순서로 저장하며 사진은 요청 배열의 순서대로 표시됩니다. 새 게시물은 기본적으로 초안이며 `isPublished: true`로 저장한 게시물만 공개 목록과 상세에 나타납니다. 관리자 요청에는 로그인 토큰이 필요합니다.

| 요청 | 기능 |
| --- | --- |
| `GET /api/activities` | 공개된 활동 목록 |
| `GET /api/activities/{id}` | 공개된 활동 상세 |
| `GET /api/admin/activities` | 초안을 포함한 전체 목록 |
| `GET /api/admin/activities/{id}` | 초안을 포함한 상세 |
| `POST /api/admin/activities` | 활동 등록 |
| `PUT /api/admin/activities/{id}` | 활동과 사진 전체 교체 |
| `DELETE /api/admin/activities/{id}` | 활동 메타데이터 삭제 |

등록·수정 본문에는 `title`, 시간대가 포함된 `publishedAt`, `summary`, `isPublished`, 한 장 이상인 `photos` 배열을 넣습니다. 사진 항목은 `{"src":"/gallery/example.jpg","alt":"사진 설명"}` 형태입니다. 전시와 같은 업로드 API에서 받은 `/media/...` 주소를 사용할 수 있습니다. 운영진 화면은 http://127.0.0.1:4321/admin/activities/ 이며, 공개 목록과 상세는 `/gallery/activities/`, `/activities/{id}/`입니다. 홈의 최근 활동도 공개 API를 사용합니다.

개발용 화면 예시가 필요하면 마이그레이션 후 `backend`에서 `.\.venv\Scripts\python -m scripts.seed_sample_gallery`를 실행하세요. 제목이 같은 샘플은 중복 등록하지 않고, 기존 게시물은 변경하지 않습니다. 샘플 활동 3건과 전시 2건은 공개 사진을 사용하며 실제 동아리 행사나 회원 작품이 아닙니다. 사진 출처는 `frontend/public/gallery/SOURCES.md`에 있습니다.

## 전시 사진 업로드

로그인한 운영진은 `POST /api/admin/photos`에 `Authorization: Bearer <access_token>` 헤더와 multipart 폼의 `file` 필드로 사진을 올릴 수 있습니다. 응답에는 전시 게시물의 사진 `src`에 넣을 `/media/<파일명>` 경로, 가로·세로 크기, MIME 형식, 파일 크기가 들어갑니다. JPEG·PNG·WebP 정지 이미지만 받으며 파일은 최대 20 MiB, 해상도는 최대 2,500만 픽셀입니다. 파일명은 서버가 새로 만듭니다.

`GET /media/<파일명>`은 공개 사진 주소입니다. 로그인한 운영진은 `GET /api/admin/photos`로 업로드 파일의 크기·수정 시각·활동/전시 참조 게시물을 조회하고, `DELETE /api/admin/photos/<파일명>`으로 사용하지 않는 사진을 지울 수 있습니다. 전시나 활동 게시물이 참조 중인 사진은 `409`로 삭제를 거부합니다. 목록에는 `MEDIA_DIR` 안에서 서버가 만든 파일명 형식에 맞는 JPEG·PNG·WebP 파일만 표시됩니다. 사진 주소가 실제 존재하는지는 게시물 등록 시 검사하지 않으므로 업로드 응답의 `src`를 그대로 사용하세요.

사진은 `MEDIA_DIR`에 저장합니다. 기본값은 Git에서 제외되는 `backend/uploads/`이며, 개발 환경 설정 예시는 `.env.example`에 있습니다. 로컬 파일 저장 방식이므로 서버를 여러 대 쓰거나 영구 저장소가 필요한 배포 환경에서는 공유 가능한 저장소와 공개 URL 설정이 필요합니다. 업로드 직후 사진 주소는 게시물의 공개 여부와 관계없이 접근할 수 있으므로 비공개 사진은 올리지 마세요. 프론트엔드와 백엔드 주소가 다르면 `/media/...` 경로 앞에 백엔드 주소를 붙여 표시해야 합니다.

운영진 화면 `http://127.0.0.1:4321/admin/exhibitions/`에서 로그인한 뒤 전시와 작가·작품을 등록·수정·삭제할 수 있습니다. 사진 파일을 선택하고 **업로드**를 누르면 받은 주소가 사진 칸에 채워집니다. 이어서 **전시 등록** 또는 **수정 저장**을 눌러야 게시물에 연결됩니다. 사진 칸을 제거하거나 전시 게시물을 삭제해도 업로드한 파일은 남으므로, 사용하지 않는 파일은 위 DELETE API로 따로 정리해야 합니다. **공개 게시**를 선택한 전시는 `/gallery/exhibitions/`과 `/exhibitions/{id}/`에서 바로 조회됩니다.

운영진 화면 `http://127.0.0.1:4321/admin/photos/`에서는 업로드한 파일을 미리 보고, 게시물 참조와 미사용 사진을 구분할 수 있습니다. 미사용 사진의 삭제 버튼은 확인 후 파일을 영구 삭제합니다. 미사용 여부는 이 사이트의 활동·전시 DB 참조만 검사하므로 외부에 공유한 직접 사진 주소는 확인할 수 없습니다.

프론트엔드의 홈, 활동 목록·상세, 전시 목록·상세는 Astro Node 어댑터로 요청 시 렌더링합니다. 로컬 개발은 `npm run dev`로 실행하고, 빌드 결과를 실행하려면 프론트엔드에서 `npm run build` 후 `node dist/server/entry.mjs`를 사용합니다. 배포 시에는 정적 파일 호스팅만으로 이 경로들을 제공할 수 없으며 Node 서버 실행 환경과 프론트엔드 서버가 접근할 수 있는 `PUBLIC_API_BASE_URL`이 필요합니다. 인프라 코드는 변경하지 않았습니다.
