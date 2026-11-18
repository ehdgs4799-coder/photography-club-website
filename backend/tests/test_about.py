import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.about_schemas import AboutActivitiesWrite, OfficerRead, OfficersWrite
from app.db import Base
from app.routes.about import activities, officers, save_about_activities, save_officers
from app.routes.photos import delete_photo


class AboutContentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine("sqlite+pysqlite:///:memory:")
        Base.metadata.create_all(self.engine)

    def tearDown(self) -> None:
        self.engine.dispose()

    def test_lists_can_be_reordered_and_cleared(self) -> None:
        with Session(self.engine) as session:
            result = save_about_activities(
                AboutActivitiesWrite(items=[
                    {"title": "산책", "description": "함께 사진을 찍습니다."},
                    {"title": "전시", "description": "작품을 나눕니다."},
                ]),
                session,
            )
            self.assertEqual([(item.position, item.title) for item in result], [(0, "산책"), (1, "전시")])
            save_about_activities(
                AboutActivitiesWrite(items=[{"title": "전시", "description": "작품을 나눕니다."}]),
                session,
            )
            self.assertEqual([item.title for item in activities(session)], ["전시"])
            save_about_activities(AboutActivitiesWrite(items=[]), session)
            self.assertEqual(activities(session), [])

    def test_officer_photo_is_protected_until_profile_is_removed(self) -> None:
        filename = "a" * 32 + ".jpg"
        source = f"/media/{filename}"
        with Session(self.engine) as session:
            saved = save_officers(
                OfficersWrite(items=[{
                    "name": "김사진", "role": "회장", "term": "25기",
                    "introduction": "동아리를 운영합니다.", "photoSrc": source,
                }]),
                session,
            )
            self.assertEqual(OfficerRead.model_validate(saved[0]).model_dump(by_alias=True)["photoSrc"], source)
            self.assertEqual(len(officers(session)), 1)
            with patch("app.routes.photos.get_media_dir", return_value=Path("uploads")), \
                patch("pathlib.Path.is_file", return_value=True), \
                patch("pathlib.Path.unlink") as unlink:
                with self.assertRaises(HTTPException) as blocked:
                    delete_photo(filename, session)
                self.assertEqual(blocked.exception.status_code, 409)
                save_officers(OfficersWrite(items=[]), session)
                delete_photo(filename, session)
                unlink.assert_called_once()

    def test_blank_content_and_unmanaged_photo_path_are_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            AboutActivitiesWrite(items=[{"title": " ", "description": "내용"}])
        with self.assertRaises(ValidationError):
            OfficersWrite(items=[{
                "name": "홍길동", "role": "회장", "term": "25기",
                "introduction": "소개", "photoSrc": "https://example.com/photo.jpg",
            }])


if __name__ == "__main__":
    unittest.main()
