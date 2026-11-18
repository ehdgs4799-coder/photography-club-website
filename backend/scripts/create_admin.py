"""Create or reset a local administrator account without passing passwords as CLI arguments."""

import argparse
import getpass
import re

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.db import get_engine
from app.models import AdminSession, AdminUser

USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{3,50}\Z")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or reset an IPZA administrator account")
    parser.add_argument("username", help="3-50 letters, numbers, dots, underscores or hyphens")
    parser.add_argument("--reset-password", action="store_true", help="Reset an existing account and revoke its sessions")
    args = parser.parse_args()

    if not USERNAME_PATTERN.fullmatch(args.username):
        parser.error("아이디는 영문·숫자·마침표·밑줄·하이픈 3~50자로 입력해 주세요.")

    with Session(get_engine()) as session:
        user = session.scalar(select(AdminUser).where(AdminUser.username == args.username))
        if user and not args.reset_password:
            parser.error("이미 있는 아이디입니다. 비밀번호를 바꾸려면 --reset-password를 사용하세요.")
        if not user and args.reset_password:
            parser.error("해당 아이디가 없습니다.")

        password = getpass.getpass("새 비밀번호 (12자 이상): ")
        if len(password) < 12 or len(password) > 1024:
            parser.error("비밀번호는 12~1024자로 입력해 주세요.")
        if password != getpass.getpass("비밀번호 확인: "):
            parser.error("비밀번호가 일치하지 않습니다.")

        if user:
            user.password_hash = hash_password(password)
            session.execute(delete(AdminSession).where(AdminSession.user_id == user.id))
        else:
            session.add(AdminUser(username=args.username, password_hash=hash_password(password)))
        session.commit()
    print(f"운영진 계정 '{args.username}'이(가) 준비됐습니다.")


if __name__ == "__main__":
    main()
