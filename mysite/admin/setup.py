from fastapi import FastAPI
from sqladmin import Admin

from mysite.database.db import engine
from mysite.admin.views import (
    UserProfileAdmin,
    HotelAdmin,
    RoomAdmin,
    BookingAdmin,
    ReviewAdmin,
    HotelImageAdmin,
    RoomImageAdmin,
    RefreshTokenAdmin,
)

def setup_admin(app: FastAPI):
    admin = Admin(app, engine)

    admin.add_view(UserProfileAdmin)
    admin.add_view(HotelAdmin)
    admin.add_view(RoomAdmin)
    admin.add_view(BookingAdmin)
    admin.add_view(ReviewAdmin)
    admin.add_view(HotelImageAdmin)
    admin.add_view(RoomImageAdmin)
    admin.add_view(RefreshTokenAdmin)
