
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
