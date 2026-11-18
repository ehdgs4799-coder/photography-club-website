"""Add clearly labeled layout samples without changing existing posts."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_engine
from app.models import ActivityPhoto, ActivityPost, ExhibitionArtist, ExhibitionPhoto, ExhibitionPost


def photos(items: list[tuple[str, str]]) -> list[ActivityPhoto]:
    return [ActivityPhoto(position=index, src=src, alt=alt) for index, (src, alt) in enumerate(items)]


def exhibition_artists(
    items: list[tuple[str, str, str, list[tuple[str, str]]]],
) -> list[ExhibitionArtist]:
    groups = []
    for index, (cohort, artist, title, images) in enumerate(items):
        group = ExhibitionArtist(position=index, cohort=cohort, artist=artist, title=title)
        group.photos = [
            ExhibitionPhoto(position=photo_index, src=src, alt=alt)
            for photo_index, (src, alt) in enumerate(images)
        ]
        groups.append(group)
    return groups


def main() -> None:
    activities = [
        (
            "샘플 · 부산의 해질녘",
            "2026-11-16T17:00:00+09:00",
            "공개 사진으로 구성한 화면 예시입니다. 입자 동아리의 실제 출사 기록이 아닙니다.",
            [
                ("/gallery/sample-busan-sunset.jpg", "해질녘 부산 해변과 바닷가를 걷는 사람"),
                ("/gallery/sample-busan-beach.jpg", "낮의 부산 해변과 바다"),
                ("/gallery/sample-street-day.jpg", "햇빛이 비치는 거리의 보행자"),
            ],
        ),
        (
            "샘플 · 광안리의 밤",
            "2026-11-15T19:00:00+09:00",
            "부산 야경 사진과 거리 사진으로 구성한 화면 예시입니다. 실제 동아리 활동이 아닙니다.",
            [
                ("/gallery/sample-gwangan-night.jpg", "밤에 불이 켜진 부산 광안대교"),
                ("/gallery/sample-street-night.jpg", "네온사인이 켜진 밤거리"),
            ],
        ),
        (
            "샘플 · 카메라를 들고 걷는 날",
            "2026-11-14T14:00:00+09:00",
            "촬영과 산책의 분위기를 보여주는 화면 예시입니다. 사진 속 인물은 동아리 회원이 아닙니다.",
            [
                ("/gallery/sample-camera-walk.jpg", "지도를 보며 카메라로 촬영하는 두 사람"),
                ("/gallery/sample-photographer.jpg", "카메라로 사진을 찍는 사람"),
                ("/gallery/sample-josh-day-street.jpg", "낮의 도시 거리를 걷는 사람들"),
            ],
        ),
    ]
    exhibitions = [
        (
            "샘플 · 거리의 시선",
            "2026-11-16T12:00:00+09:00",
            "공개 사진으로 전시 상세 레이아웃을 보여주는 예시입니다. 입자 전시나 회원 작품이 아닙니다.",
            [
                ("외부 사진가", "Ryoji Iwata", "도시의 밤 · 화면 예시", [
                    ("/gallery/sample-ryoji-tokyo-night.jpg", "눈 내리는 도쿄 밤거리의 보행자들"),
                    ("/gallery/sample-ryoji-street-light.jpg", "밤거리의 빛 아래 걷는 사람"),
                    ("/gallery/sample-ryoji-crossing.jpg", "도쿄 교차로를 건너는 사람들"),
                ]),
                ("외부 사진가", "Josh Hild", "길 위의 빛 · 화면 예시", [
                    ("/gallery/sample-josh-day-street.jpg", "도시의 낮 거리에서 걷는 사람들"),
                    ("/gallery/sample-josh-neon-street.jpg", "네온 빛이 드는 도심 거리"),
                    ("/gallery/sample-josh-rainy-street.jpg", "비가 내린 밤거리의 불빛"),
                ]),
            ],
        ),
        (
            "샘플 · 전시 공간의 온도",
            "2026-11-15T12:00:00+09:00",
            "전시 공간 사진으로 구성한 화면 예시입니다. 실제 입자 전시 기록이 아닙니다.",
            [
                ("샘플", "공개 이미지 모음 A", "사진 전시 공간 · 화면 예시", [
                    ("/gallery/sample-photo-exhibition.jpg", "흑백 사진이 걸린 전시 공간"),
                    ("/gallery/sample-gallery-visitors.jpg", "전시 공간을 둘러보는 관람객"),
                ]),
                ("샘플", "공개 이미지 모음 B", "전시 관람 · 화면 예시", [
                    ("/gallery/sample-gallery-orange.jpg", "주황색 벽이 있는 전시 공간"),
                    ("/gallery/sample-art-fair.jpg", "조각과 회화 작품이 전시된 공간"),
                ]),
            ],
        ),
    ]

    with Session(get_engine()) as session:
        added_activities = 0
        added_exhibitions = 0
        for title, published_at, summary, images in activities:
            if session.scalar(select(ActivityPost.id).where(ActivityPost.title == title).limit(1)) is not None:
                continue
            post = ActivityPost(
                title=title, published_at=datetime.fromisoformat(published_at),
                summary=summary, is_published=True,
            )
            post.photos = photos(images)
            session.add(post)
            added_activities += 1
        for title, published_at, summary, artists in exhibitions:
            if session.scalar(select(ExhibitionPost.id).where(ExhibitionPost.title == title).limit(1)) is not None:
                continue
            post = ExhibitionPost(
                title=title, published_at=datetime.fromisoformat(published_at),
                summary=summary, period="화면 예시 · 실제 전시 아님", is_published=True,
            )
            post.artists = exhibition_artists(artists)
            session.add(post)
            added_exhibitions += 1
        session.commit()
    print(f"샘플 활동 {added_activities}개, 샘플 전시 {added_exhibitions}개 추가")


if __name__ == "__main__":
    main()
