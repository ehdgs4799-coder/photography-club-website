from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class ScheduleEvent(Base):
    __tablename__ = "schedule_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)


class AdminUser(Base):
    __tablename__ = "admin_users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class AdminSession(Base):
    __tablename__ = "admin_sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("admin_users.id", ondelete="CASCADE"), index=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)


class AdminLoginThrottle(Base):
    __tablename__ = "admin_login_throttles"

    username_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    failed_count: Mapped[int] = mapped_column(nullable=False, default=0)
    window_started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    blocked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)


class AboutActivity(Base):
    __tablename__ = "about_activities"

    id: Mapped[int] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)


class OfficerProfile(Base):
    __tablename__ = "officer_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    position: Mapped[int] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(100), nullable=False)
    term: Mapped[str] = mapped_column(String(100), nullable=False)
    introduction: Mapped[str] = mapped_column(Text, nullable=False)
    photo_src: Mapped[str | None] = mapped_column(String(2048))


class ExhibitionPost(Base):
    __tablename__ = "exhibition_posts"
    __table_args__ = (Index("ix_exhibition_posts_public", "is_published", "published_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    period: Mapped[str | None] = mapped_column(String(200))
    venue: Mapped[str | None] = mapped_column(String(200))
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    artists: Mapped[list["ExhibitionArtist"]] = relationship(
        back_populates="post", cascade="all, delete-orphan", order_by="ExhibitionArtist.position"
    )


class ExhibitionArtist(Base):
    __tablename__ = "exhibition_artists"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("exhibition_posts.id", ondelete="CASCADE"), index=True, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)
    cohort: Mapped[str] = mapped_column(String(100), nullable=False)
    artist: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    post: Mapped[ExhibitionPost] = relationship(back_populates="artists")
    photos: Mapped[list["ExhibitionPhoto"]] = relationship(
        back_populates="artist_group", cascade="all, delete-orphan", order_by="ExhibitionPhoto.position"
    )


class ExhibitionPhoto(Base):
    __tablename__ = "exhibition_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    artist_id: Mapped[int] = mapped_column(ForeignKey("exhibition_artists.id", ondelete="CASCADE"), index=True, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)
    src: Mapped[str] = mapped_column(String(2048), nullable=False)
    alt: Mapped[str] = mapped_column(String(300), nullable=False)
    artist_group: Mapped[ExhibitionArtist] = relationship(back_populates="photos")


class ActivityPost(Base):
    __tablename__ = "activity_posts"
    __table_args__ = (Index("ix_activity_posts_public", "is_published", "published_at"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    photos: Mapped[list["ActivityPhoto"]] = relationship(
        back_populates="post", cascade="all, delete-orphan", order_by="ActivityPhoto.position"
    )


class ActivityPhoto(Base):
    __tablename__ = "activity_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    post_id: Mapped[int] = mapped_column(ForeignKey("activity_posts.id", ondelete="CASCADE"), index=True, nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)
    src: Mapped[str] = mapped_column(String(2048), nullable=False)
    alt: Mapped[str] = mapped_column(String(300), nullable=False)
    post: Mapped[ActivityPost] = relationship(back_populates="photos")
