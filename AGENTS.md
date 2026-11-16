
# Photography Club Website

## Project Overview
대학교 사진 동아리 홈페이지 개발 프로젝트.

## Tech Stack
- Frontend: Astro, TypeScript, Tailwind CSS, React
- Backend: Python, FastAPI
- Database: PostgreSQL
- Infrastructure: AWS, Terraform

## Features
- 동아리 소개
- 사진 갤러리 및 전시 아카이브
- 월별 일정
- 운영진 관리자 페이지
- 일반 게시판은 구현하지 않음
- 공개 기능은 동아리 소개, 사진 갤러리, 월별 일정이다.
- 운영진은 관리자 페이지에서 사진과 일정을 관리한다.
- FE는 Astro + TypeScript + Tailwind CSS, BE는 Python FastAPI를 사용한다.

## Working Rules
- 한국어로 설명한다.
- 한 번에 하나의 기능을 구현한다.
- 불필요한 라이브러리를 추가하지 않는다.
- 기존 코드를 수정하기 전에 구조를 확인한다.
- 변경 후 가능한 테스트와 빌드를 실행한다.
- 수정한 파일과 테스트 결과를 요약한다.
- 오류가 있다면 숨기지 않고 보고한다.

## Infrastructure Boundaries
- infra/ 디렉터리의 코드는 사용자가 직접 작성한다.
- 요청받지 않은 Terraform 수정은 금지한다.
- AWS 리소스를 생성하거나 삭제하지 않는다.
- 실제 클라우드 배포는 사용자 승인 후 진행한다.
- 인증 정보와 Secret을 코드에 포함하지 않는다.


## 작업 범위
- Codex의 기본 구현 범위는 `frontend/`와 `backend/`다.
- Terraform, GitHub Actions 배포 설정, 실제 클라우드 리소스 변경은 사용자가 직접 담당한다.
- 앱 변경에 인프라 수정이 필요하면, 필요한 설정과 이유를 정리하고 사용자에게 전달한다.
- FastAPI 앱은 로컬에서 Uvicorn으로 실행할 수 있게 유지하고, Lambda 연결 코드는 별도 진입점에 둔다.

## 작업 및 검증
- 기존 코드 구조를 확인한 뒤 요청받은 기능 범위에서 수정한다.
- 환경변수가 필요하면 `.env.example`에 이름과 예시 값을 추가한다.
- 변경한 기능에 해당하는 로컬 빌드나 테스트를 실행한다.
- 작업 후 변경 사항, 검증 결과, 직접 확인할 방법을 한국어로 짧게 정리한다.
