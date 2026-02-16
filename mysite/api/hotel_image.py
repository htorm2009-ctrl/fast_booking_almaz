from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from mysite.database.models import HotelImage
from mysite.database.schema import HotelImageInputSchema, HotelImageOutSchema
from mysite.api.deps import get_db

hotel_image_router = APIRouter(prefix="/hotel-images", tags=["Hotel Images CRUD"])


@hotel_image_router.post("/", response_model=HotelImageOutSchema)
async def create_image(image: HotelImageInputSchema, db: Session = Depends(get_db)):
    image_db = HotelImage(**image.dict())
    db.add(image_db)
    db.commit()
    db.refresh(image_db)
    return image_db


@hotel_image_router.get("/", response_model=List[HotelImageOutSchema])
async def list_images(db: Session = Depends(get_db)):
    return db.query(HotelImage).all()


@hotel_image_router.delete("/{image_id}")
async def delete_image(image_id: int, db: Session = Depends(get_db)):
    img = db.query(HotelImage).filter(HotelImage.id == image_id).first()
    if not img:
        raise HTTPException(status_code=404, detail="Image not found")

    db.delete(img)
    db.commit()
    return {"message": "deleted"}
