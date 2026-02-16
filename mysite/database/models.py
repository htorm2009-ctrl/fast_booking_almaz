from __future__ import annotations

from datetime import date, datetime
from enum import Enum as PyEnum
from typing import Optional, List

from sqlalchemy import (
    Integer, String, Enum, Date, ForeignKey, Text, DateTime, Float,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base



class RoleChoices(str, PyEnum):
    client = "CLIENT"
    owner = "OWNER"
    admin = "ADMIN"


class RoomStatusChoices(str, PyEnum):
    free = "FREE"
    booked = "BOOKED"
    occupied = "OCCUPIED"


class BookingStatusChoices(str, PyEnum):
    active = "ACTIVE"
    canceled = "CANCELED"



class UserProfile(Base):
    __tablename__ = "profile"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))  # хранить ХЭШ!
    role: Mapped[RoleChoices] = mapped_column(Enum(RoleChoices), default=RoleChoices.client)

    data_registered: Mapped[date] = mapped_column(Date, default=date.today)

    # relations
    owned_hotels: Mapped[List["Hotel"]] = relationship(back_populates="owner", cascade="all,delete-orphan")
    user_reviews: Mapped[List["Review"]] = relationship(back_populates="user", cascade="all,delete-orphan")
    user_bookings: Mapped[List["Booking"]] = relationship(back_populates="user", cascade="all,delete-orphan")
    user_tokens: Mapped[List["RefreshToken"]] = relationship(back_populates="token_user", cascade="all,delete-orphan")

    def __str__(self):
        return f"{self.email} ({self.role})"


class RefreshToken(Base):
    __tablename__ = "refresh_token"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"))

    token: Mapped[str] = mapped_column(String(500))
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    token_user: Mapped["UserProfile"] = relationship(back_populates="user_tokens")



class Hotel(Base):
    __tablename__ = "hotel"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"))

    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    address: Mapped[str] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100))

    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    owner: Mapped["UserProfile"] = relationship(back_populates="owned_hotels")
    rooms: Mapped[List["Room"]] = relationship(back_populates="hotel", cascade="all,delete-orphan")
    images: Mapped[List["HotelImage"]] = relationship(back_populates="hotel", cascade="all,delete-orphan")
    reviews: Mapped[List["Review"]] = relationship(back_populates="hotel", cascade="all,delete-orphan")


class HotelImage(Base):
    __tablename__ = "hotel_image"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    image: Mapped[str] = mapped_column(String(500))  # путь/URL
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotel.id", ondelete="CASCADE"))

    hotel: Mapped["Hotel"] = relationship(back_populates="images")



class Room(Base):
    __tablename__ = "room"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotel.id", ondelete="CASCADE"))

    room_name: Mapped[str] = mapped_column(String(120))
    capacity: Mapped[int] = mapped_column(Integer)
    price_per_night: Mapped[float] = mapped_column(Float)

    status: Mapped[RoomStatusChoices] = mapped_column(
        Enum(RoomStatusChoices),
        default=RoomStatusChoices.free
    )

    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    hotel: Mapped["Hotel"] = relationship(back_populates="rooms")
    images: Mapped[List["RoomImage"]] = relationship(back_populates="room", cascade="all,delete-orphan")
    bookings: Mapped[List["Booking"]] = relationship(back_populates="room", cascade="all,delete-orphan")


class RoomImage(Base):
    __tablename__ = "room_image"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    image: Mapped[str] = mapped_column(String(500))
    room_id: Mapped[int] = mapped_column(ForeignKey("room.id", ondelete="CASCADE"))

    room: Mapped["Room"] = relationship(back_populates="images")



class Review(Base):
    __tablename__ = "review"
    __table_args__ = (
        UniqueConstraint("user_id", "hotel_id", name="uq_review_user_hotel"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"))
    hotel_id: Mapped[int] = mapped_column(ForeignKey("hotel.id", ondelete="CASCADE"))

    rating: Mapped[int] = mapped_column(Integer)  # 1..5 проверим в pydantic/endpoint
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["UserProfile"] = relationship(back_populates="user_reviews")
    hotel: Mapped["Hotel"] = relationship(back_populates="reviews")



class Booking(Base):
    __tablename__ = "booking"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"))
    room_id: Mapped[int] = mapped_column(ForeignKey("room.id", ondelete="CASCADE"))

    date_from: Mapped[date] = mapped_column(Date)
    date_to: Mapped[date] = mapped_column(Date)

    status: Mapped[BookingStatusChoices] = mapped_column(
        Enum(BookingStatusChoices),
        default=BookingStatusChoices.active
    )

    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["UserProfile"] = relationship(back_populates="user_bookings")
    room: Mapped["Room"] = relationship(back_populates="bookings")
