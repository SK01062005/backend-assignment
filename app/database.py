from pymongo import MongoClient

# Update this URI if yours is different (e.g., if you have a password)
MONGO_URI = "mongodb://localhost:27017"

client = MongoClient(MONGO_URI)
db = client["backend_assignment"]  # This creates/connects to your database