from pymongo import MongoClient
import os
import logging

# MongoDB configuration
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "fraudguard"

# Initialize MongoDB connection
try:
    mongo_client = MongoClient(MONGO_URI)
    db = mongo_client[DB_NAME]
    
    # Collections
    users_collection = db['users']
    messages_collection = db['messages']
    transactions_collection = db['transactions']
    
    # Create indexes
    users_collection.create_index("username", unique=True)
    users_collection.create_index("email", unique=True)
    
    logging.info("MongoDB connection established successfully")
except Exception as e:
    logging.error(f"Error connecting to MongoDB: {str(e)}")
    db = None