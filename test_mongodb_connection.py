
from pymongo import MongoClient
from pymongo.errors import PyMongoError

MONGO_URI = "mongodb://127.0.0.1:27017/"
DATABASE_NAME = "bank_marketing_db"
COLLECTION_NAME = "customers"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

    # Check that MongoDB is responding.
    client.admin.command("ping")
    print("MongoDB connection successful!")

    db = client[DATABASE_NAME]
    collection = db[COLLECTION_NAME]

    # Count records without changing them.
    total_records = collection.count_documents({})

    print(f"Database: {DATABASE_NAME}")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Total customer records: {total_records}")

    # Display one example record.
    sample = collection.find_one({}, {"_id": 0})
    print("\nSample customer record:")
    print(sample)

except PyMongoError as error:
    print("MongoDB connection or query failed:")
    print(error)

finally:
    if "client" in locals():
        client.close()
