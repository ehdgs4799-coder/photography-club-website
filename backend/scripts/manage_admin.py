"""List, disable, or re-enable administrator accounts from the server CLI."""

import argparse
import getpass

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.db import get_engine
from app.models import AdminSession, AdminUser


def list_admins(session: Session) -> list[tuple[str, bool]]:
    users = session.scalars(select(AdminUser).order_by(AdminUser.username)).all()
    return [(user.username, user.is_active) for user in users]


def disable_admin(session: Session, username: str) -> None:
    # Lock the account rows in one order so two operators cannot disable the
    # last two active accounts at the same time.
    users = session.scalars(select(AdminUser).order_by(AdminUser.id).with_for_update()).all()
    user = next((candidate for candidate in users if candidate.username == username), None)
    if user is None:
        raise ValueError("해당 아이디가 없습니다.")
    if user.is_active and sum(candidate.is_active for candidate in users) <= 1:
        raise ValueError("마지막 활성 운영진 계정은 비활성화할 수 없습니다.")
    user.is_active = False
    session.execute(delete(AdminSession).where(AdminSession.user_id == user.id))


def enable_admin(session: Session, username: str, new_password: str) -> None:
    user = session.scalar(select(AdminUser).where(AdminUser.username == username).with_for_update())
    if user is None:
        raise ValueError("해당 아이디가 없습니다.")
    if user.is_active:
        raise ValueError("이미 활성 상태입니다. 비밀번호만 변경하려면 create_admin --reset-password를 사용하세요.")
    if not 12 <= len(new_password) <= 1024:
        raise ValueError("비밀번호는 12~1024자로 입력해 주세요.")
    user.password_hash = hash_password(new_password)
    user.is_active = True
    session.execute(delete(AdminSession).where(AdminSession.user_id == user.id))


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage IPZA administrator accounts")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="List account names and active states")
    for command in ("disable", "enable"):
        commands.add_parser(command).add_argument("username")
    args = parser.parse_args()

    with Session(get_engine()) as session:
        if args.command == "list":
            for username, is_active in list_admins(session):
                print(f"{username}\t{'활성' if is_active else '비활성'}")
            return

        try:
            if args.command == "disable":
                disable_admin(session, args.username)
            else:
                if not session.scalar(select(AdminUser.id).where(AdminUser.username == args.username)):
                    raise ValueError("해당 아이디가 없습니다.")
                password = getpass.getpass("새 비밀번호 (12자 이상): ")
                if password != getpass.getpass("비밀번호 확인: "):
                    raise ValueError("비밀번호가 일치하지 않습니다.")
                enable_admin(session, args.username, password)
        except ValueError as error:
            parser.error(str(error))
        session.commit()
    print(f"운영진 계정 '{args.username}'이(가) {'비활성화' if args.command == 'disable' else '활성화'}됐습니다.")


if __name__ == "__main__":
    main()
