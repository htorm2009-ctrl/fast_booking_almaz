from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import timedelta, datetime

from mysite.database.db import SessionLocal
from mysite.database.models import UserProfile, RefreshToken
from mysite.database.schema import (
    UserProfileInputSchema,
    UserLoginSchema,
    UserProfileOutSchema,
    TokenOutSchema
)
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_LIFETIME, REFRESH_TOKEN_LIFETIME

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

auth_router = APIRouter(prefix="/auth", tags=["auth"])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expires = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=int(ACCESS_TOKEN_LIFETIME)))
    to_encode.update({"exp": expires, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict) -> str:
    # refresh обычно в днях
    expires = datetime.utcnow() + timedelta(days=int(REFRESH_TOKEN_LIFETIME))
    to_encode = data.copy()
    to_encode.update({"exp": expires, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> UserProfile:
    payload = decode_token(token)

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid access token")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    user = db.query(UserProfile).filter(UserProfile.user_name == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


@auth_router.post("/register", response_model=dict)
async def register(user: UserProfileInputSchema, db: Session = Depends(get_db)):
    email_db = db.query(UserProfile).filter(UserProfile.email == user.email).first()
    user_db = db.query(UserProfile).filter(UserProfile.user_name == user.user_name).first()

    if user_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    if email_db:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed = get_password_hash(user.password)

    user_data = UserProfile(
        first_name=user.first_name,
        last_name=user.last_name,
        user_name=user.user_name,
        email=user.email,
        age=user.age,
        phone_number=user.phone_number,
        password=hashed,
    )
    db.add(user_data)
    db.commit()
    db.refresh(user_data)
    return {"message": "registered"}


@auth_router.post("/login", response_model=TokenOutSchema)
async def login(user: UserLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.user_name == user.username).first()

    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    access_token = create_access_token({"sub": user_db.user_name})
    refresh_token = create_refresh_token({"sub": user_db.user_name})

    token_db = RefreshToken(user_id=user_db.id, token=refresh_token)
    db.add(token_db)
    db.commit()

    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "Bearer"}


@auth_router.post("/logout", response_model=dict)
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(status_code=401, detail="Incorrect token")

    db.delete(stored_token)
    db.commit()

    return {"message": "logout"}


@auth_router.post("/refresh", response_model=dict)
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(status_code=401, detail="Incorrect token")

    payload = decode_token(refresh_token)

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Not a refresh token")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid refresh payload")

    new_access = create_access_token({"sub": username})

    return {"access_token": new_access, "token_type": "bearer"}


@auth_router.get("/me", response_model=UserProfileOutSchema)
async def me(user: UserProfile = Depends(get_current_user)):
    return user
