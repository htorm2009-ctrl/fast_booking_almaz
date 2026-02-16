from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel, EmailStr, Field

from .models import RoleChoices, RoomStatusChoices, BookingStatusChoices



class UserProfileInputSchema(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    role: RoleChoices = RoleChoices.client


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class UserProfileOutSchema(BaseModel):
    id: int
    email: EmailStr
    role: RoleChoices
    data_registered: date


class TokenOutSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"



class HotelInputSchema(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    city: str


class HotelOutSchema(BaseModel):
    id: int
    owner_id: int
    name: str
    description: Optional[str]
    address: str
    city: str
    created_date: datetime



class HotelImageInputSchema(BaseModel):
    image: str
    hotel_id: int


class HotelImageOutSchema(BaseModel):
    id: int
    image: str
    hotel_id: int



class RoomInputSchema(BaseModel):
    hotel_id: int
    room_name: str
    capacity: int = Field(ge=1)
    price_per_night: float = Field(gt=0)


class RoomUpdateSchema(BaseModel):
    room_name: Optional[str] = None
    capacity: Optional[int] = Field(default=None, ge=1)
    price_per_night: Optional[float] = Field(default=None, gt=0)
    status: Optional[RoomStatusChoices] = None


class RoomOutSchema(BaseModel):
    id: int
    hotel_id: int
    room_name: str
    capacity: int
    price_per_night: float
    status: RoomStatusChoices
    created_date: datetime


# =========================
# ROOM IMAGE
# =========================

class RoomImageInputSchema(BaseModel):
    image: str
    room_id: int


class RoomImageOutSchema(BaseModel):
    id: int
    image: str
    room_id: int


# =========================
# REVIEW
# =========================

class ReviewInputSchema(BaseModel):
    hotel_id: int
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None


class ReviewOutSchema(BaseModel):
    id: int
    user_id: int
    hotel_id: int
    rating: int
    comment: Optional[str]
    created_date: datetime


# =========================
# BOOKING
# =========================

class BookingInputSchema(BaseModel):
    room_id: int
    date_from: date
    date_to: date


class BookingOutSchema(BaseModel):
    id: int
    user_id: int
    room_id: int
    date_from: date
    date_to: date
    status: BookingStatusChoices
    created_date: datetime



class HotelsOutList(BaseModel):
    items: List[HotelOutSchema]


class RoomsOutList(BaseModel):
    items: List[RoomOutSchema]


class ReviewsOutList(BaseModel):
    items: List[ReviewOutSchema]


class BookingsOutList(BaseModel):
    items: List[BookingOutSchema]
