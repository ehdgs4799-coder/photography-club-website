import unittest
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.auth import verify_password
from app.models import AdminSession, AdminUser
from scripts.manage_admin import disable_admin, enable_admin, list_admins


class ManageAdminTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite+pysqlite:///:memory:")
        AdminUser.__table__.create(self.engine)
        AdminSession.__table__.create(self.engine)
        with Session(self.engine) as session:
            session.add_all(
                [
                    AdminUser(username="first", password_hash="old-hash", is_active=True),
                    AdminUser(username="second", password_hash="old-hash", is_active=True),
                ]
            )
            session.commit()

    def tearDown(self) -> None:
        self.engine.dispose()

    def test_disable_revokes_sessions_and_preserves_last_active_account(self) -> None:
        with Session(self.engine) as session:
            first = session.scalar(select(AdminUser).where(AdminUser.username == "first"))
            session.add(
                AdminSession(
                    token_hash="a" * 64,
                    user_id=first.id,
                    expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
                )
            )
            session.commit()
            disable_admin(session, "first")
            session.commit()
            self.assertEqual(list_admins(session), [("first", False), ("second", True)])
            self.assertIsNone(session.get(AdminSession, "a" * 64))
            with self.assertRaisesRegex(ValueError, "마지막 활성"):
                disable_admin(session, "second")
            session.rollback()
            self.assertTrue(session.scalar(select(AdminUser).where(AdminUser.username == "second")).is_active)

    def test_enable_requires_new_password(self) -> None:
        with Session(self.engine) as session:
            disable_admin(session, "first")
            session.commit()
            with self.assertRaisesRegex(ValueError, "12~1024"):
                enable_admin(session, "first", "short")
            session.rollback()
            enable_admin(session, "first", "a-new-long-password")
            session.commit()
            first = session.scalar(select(AdminUser).where(AdminUser.username == "first"))
            self.assertTrue(first.is_active)
            self.assertTrue(verify_password("a-new-long-password", first.password_hash))


if __name__ == "__main__":
    unittest.main()
