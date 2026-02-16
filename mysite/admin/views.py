from sqladmin import ModelView
from mysite.database.models import (
    UserProfile,
    Hotel,
    Room,
    Booking,
    Review,
    HotelImage,
    RoomImage,
    RefreshToken,
)


# ================= USER =================
class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = "__all__"
    name = "User"
    name_plural = "Users"


# ================= HOTEL =================
class HotelAdmin(ModelView, model=Hotel):
    column_list = "__all__"


# ================= ROOM =================
class RoomAdmin(ModelView, model=Room):
    column_list = "__all__"


# ================= BOOKING =================
class BookingAdmin(ModelView, model=Booking):
    column_list = "__all__"


# ================= REVIEW =================
class ReviewAdmin(ModelView, model=Review):
    column_list = "__all__"


# ================= HOTEL IMAGE =================
class HotelImageAdmin(ModelView, model=HotelImage):
    column_list = "__all__"


# ================= ROOM IMAGE =================
class RoomImageAdmin(ModelView, model=RoomImage):
    column_list = "__all__"


# ================= REFRESH TOKEN =================
class RefreshTokenAdmin(ModelView, model=RefreshToken):
    column_list = "__all__"
