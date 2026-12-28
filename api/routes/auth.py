from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from auth import create_token, hash_password, verify_password
from db import get_db
from models import User

router = APIRouter(prefix="/auth")

class Credentials(BaseModel):
    email: str
    password: str

@router.post("/register", status_code=201)
def register(body: Credentials, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    if "@" not in email or not (8 <= len(body.password) <= 72):
        raise HTTPException(400, "Enter a valid email and a password of 8 to 72 characters")
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "This email is already registered")
    user = User(email=email, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email}

@router.post("/login")
def login(body: Credentials, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email.strip().lower()).first()
    if user is None or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": create_token(user.id), "token_type": "bearer"}