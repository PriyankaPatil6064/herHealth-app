# from pymongo import MongoClient

# MONGO_URL = "mongodb://localhost:27017"  # or MongoDB Atlas URI
# client = MongoClient(MONGO_URL)
# db = client["herhealth"]
# users_collection = db["users"]

from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["herhealth_ai"]
users_collection = db["users"]
