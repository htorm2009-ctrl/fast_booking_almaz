from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import Room
from mysite.database.schema import RoomInputSchema, RoomOutSchema
from mysite.api.deps import get_db

room_router = APIRouter(prefix="/rooms", tags=["Room CRUD"])


@room_router.post("/", response_model=RoomOutSchema)
async def create_room(room: RoomInputSchema, db: Session = Depends(get_db)):
    room_db = Room(**room.dict())
    db.add(room_db)
    db.commit()
    db.refresh(room_db)
    return room_db


@room_router.get("/", response_model=List[RoomOutSchema])
async def list_rooms(db: Session = Depends(get_db)):
    return db.query(Room).all()


@room_router.delete("/{room_id}")
async def delete_room(room_id: int, db: Session = Depends(get_db)):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    db.delete(room)
    db.commit()
    return {"message": "deleted"}
