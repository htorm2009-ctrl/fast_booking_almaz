from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import RoomImage
from mysite.database.schema import RoomImageInputSchema, RoomImageOutSchema
from mysite.api.deps import get_db

room_image_router = APIRouter(prefix="/room-images", tags=["Room Images CRUD"])


@room_image_router.post("/", response_model=RoomImageOutSchema)
async def create_image(image: RoomImageInputSchema, db: Session = Depends(get_db)):
    image_db = RoomImage(**image.dict())
    db.add(image_db)
    db.commit()
    db.refresh(image_db)
    return image_db


@room_image_router.get("/", response_model=List[RoomImageOutSchema])
async def list_images(db: Session = Depends(get_db)):
    return db.query(RoomImage).all()


@room_image_router.delete("/{image_id}")
async def delete_image(image_id: int, db: Session = Depends(get_db)):
    img = db.query(RoomImage).filter(RoomImage.id == image_id).first()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    db.delete(img)
    db.commit()
    return {"message": "deleted"}
