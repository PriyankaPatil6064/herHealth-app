from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import users_collection
import bcrypt, jwt, datetime

router = APIRouter(prefix="/auth", tags=["Auth"])

SECRET_KEY = "supersecretkey"  # keep safe

class User(BaseModel):
    email: str
    password: str

@router.post("/signup")
def signup(user: User):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")
    hashed_pw = bcrypt.hashpw(user.password.encode("utf-8"), bcrypt.gensalt())
    users_collection.insert_one({"email": user.email, "password": hashed_pw})
    return {"message": "Signup successful"}

@router.post("/login")
def login(user: User):
    db_user = users_collection.find_one({"email": user.email})
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if not bcrypt.checkpw(user.password.encode("utf-8"), db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {"email": user.email, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)},
        SECRET_KEY,
        algorithm="HS256"
    )
    return {"message": "Login successful", "token": token}
