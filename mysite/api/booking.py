from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import Booking
from mysite.database.schema import BookingInputSchema, BookingOutSchema
from mysite.api.deps import get_db

booking_router = APIRouter(prefix="/bookings", tags=["Booking CRUD"])


@booking_router.post("/", response_model=BookingOutSchema)
async def create_booking(booking: BookingInputSchema, db: Session = Depends(get_db)):
    booking_db = Booking(**booking.dict())
    db.add(booking_db)
    db.commit()
    db.refresh(booking_db)
    return booking_db


@booking_router.get("/", response_model=List[BookingOutSchema])
async def list_bookings(db: Session = Depends(get_db)):
    return db.query(Booking).all()
