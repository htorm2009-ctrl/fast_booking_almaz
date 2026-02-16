from fastapi import FastAPI
import uvicorn
from mysite.admin.setup import setup_admin
from mysite.api import auth, hotels, rooms, review, booking, hotel_image, room_image

hotel_app = FastAPI()

hotel_app.include_router(auth.auth_router)
hotel_app.include_router(hotels.hotel_router)
hotel_app.include_router(rooms.room_router)
hotel_app.include_router(review.review_router)
hotel_app.include_router(booking.booking_router)
hotel_app.include_router(hotel_image.hotel_image_router)
hotel_app.include_router(room_image.room_image_router)
setup_admin(hotel_app)

if __name__ == "__main__":
    uvicorn.run(hotel_app, host="127.0.0.1", port=8000, reload=True)

@hotel_app.get("/")
async def root():
    return {"status": "ok", "docs": "/docs"}