from fastapi import FastAPI, HTTPException, Depends, Body
from fastapi.security import OAuth2PasswordBearer
from fastapi.middleware.cors import CORSMiddleware
from bson import ObjectId
import os
import joblib
from pydantic import BaseModel
import numpy as np

# --- PATH CONFIG --- ✅
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "pcos_model.pkl")
FEATURES_PATH = os.path.join(BASE_DIR, "pcos_features.pkl")
MEDIANS_PATH = os.path.join(BASE_DIR, "pcos_medians.pkl")

# backend/main.py (add or paste in)
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Absolute imports for your own modules
from backend.database import users_collection
from backend.models.models import UserSignup, UserLogin, Token
from backend.auth import hash_password, verify_password, create_access_token, decode_access_token

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

@app.get("/test-db")
async def test_db():
    try:
        users_collection.find_one()
        return {"status": "DB connected"}
    except Exception as e:
        return {"status": "DB failed", "error": str(e)}

@app.post("/signup")
def signup(user: UserSignup):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = hash_password(user.password)
    new_user = {"name": user.name, "email": user.email, "password": hashed_pw}
    result = users_collection.insert_one(new_user)

    # Create JWT token for new user
    token = create_access_token({"sub": str(result.inserted_id)})

    return {
        "message": "Signup successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "_id": str(result.inserted_id),
            "name": user.name,
            "email": user.email
        }
    }


@app.post("/login")
def login(user: UserLogin):
    db_user = users_collection.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(db_user["_id"])})

    # Build user object to return (do NOT include password)
    user_resp = {
        "_id": str(db_user["_id"]),
        "name": db_user.get("name"),
        "email": db_user.get("email")
    }

    return {"access_token": token, "token_type": "bearer", "user": user_resp}


@app.get("/profile")
def get_profile(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    db_user = users_collection.find_one({"_id": ObjectId(user_id)}, {"password": 0})
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db_user["_id"] = str(db_user["_id"])
    return {"user": db_user}

@app.put("/profile")
def update_profile(
    name: str = Body(...),
    email: str = Body(...),
    password: str = Body(...),
    token: str = Depends(oauth2_scheme)
):
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    existing_user = users_collection.find_one({"email": email, "_id": {"$ne": ObjectId(user_id)}})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already in use by another account")

    hashed_pw = hash_password(password)
    result = users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"name": name, "email": email, "password": hashed_pw}}
    )

    if result.modified_count == 0:
        return {"message": "No changes made"}

    return {"message": "Profile updated successfully"}




# --- LOAD MODEL & METADATA --- ✅
try:
    model = joblib.load(MODEL_PATH)
    feature_names = joblib.load(FEATURES_PATH)
    medians = joblib.load(MEDIANS_PATH)
except Exception as e:
    raise RuntimeError(f"Could not load model or metadata: {e}")

# --- FASTAPI APP ---
app = FastAPI()

# Example request schema
class PCOSInput(BaseModel):
    Age: float
    Weight: float
    Height: float
    BMI: float
    Cycle: float
    Hip: float
    Waist: float
    WaistHipRatio: float
    WeightGain: float
    HairGrowth: float
    SkinDarkening: float
    HairLoss: float
    Acne: float

@app.post("/predict")
def predict(data: PCOSInput):
    try:
        input_dict = data.dict()

        # Ensure correct feature order
        input_values = []
        for col in feature_names:
            val = input_dict.get(col, None)
            if val is None:
                val = medians[col]  # fill missing
            input_values.append(val)

        X = np.array(input_values).reshape(1, -1)
        pred = model.predict(X)[0]
        proba = model.predict_proba(X)[0][1]

        return {
            "prediction": int(pred),
            "probability": float(proba)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
