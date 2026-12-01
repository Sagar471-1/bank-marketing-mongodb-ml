
from pymongo import MongoClient

# Step 1: Connect to MongoDB
client = MongoClient("mongodb://127.0.0.1:27017/")
db = client["bank_marketing_db"]

print("Connected to MongoDB successfully!")

try:
    # Step 2: Define the schema validation rules
    validator = {
        "$jsonSchema": {
            "bsonType": "object",
            "required": [
                "age", "job", "marital", "education", "default",
                "balance", "housing", "loan", "contact", "day",
                "month", "duration", "campaign", "pdays",
                "previous", "poutcome", "y"
            ],
            "properties": {
                "_id": {"bsonType": "objectId"},
                "age": {"bsonType": ["int", "long"]},
                "job": {
                    "bsonType": "string",
                    "enum": [
                        "admin.", "unknown", "unemployed", "management",
                        "housemaid", "entrepreneur", "student", "blue-collar",
                        "self-employed", "retired", "technician", "services"
                    ]
                },
                "marital": {
                    "bsonType": "string",
                    "enum": ["married", "divorced", "single"]
                },
                "education": {
                    "bsonType": "string",
                    "enum": ["unknown", "secondary", "primary", "tertiary"]
                },
                "default": {
                    "bsonType": "string",
                    "enum": ["yes", "no"]
                },
                "balance": {"bsonType": ["int", "long"]},
                "housing": {
                    "bsonType": "string",
                    "enum": ["yes", "no"]
                },
                "loan": {
                    "bsonType": "string",
                    "enum": ["yes", "no"]
                },
                "contact": {
                    "bsonType": "string",
                    "enum": ["unknown", "telephone", "cellular"]
                },
                "day": {"bsonType": ["int", "long"]},
                "month": {
                    "bsonType": "string",
                    "enum": [
                        "jan", "feb", "mar", "apr", "may", "jun",
                        "jul", "aug", "sep", "oct", "nov", "dec"
                    ]
                },
                "duration": {"bsonType": ["int", "long"]},
                "campaign": {"bsonType": ["int", "long"]},
                "pdays": {"bsonType": ["int", "long"]},
                "previous": {"bsonType": ["int", "long"]},
                "poutcome": {
                    "bsonType": "string",
                    "enum": ["unknown", "other", "failure", "success"]
                },
                "y": {
                    "bsonType": "string",
                    "enum": ["yes", "no"]
                }
            },
            "additionalProperties": False
        }
    }

    print("Schema validation rules defined successfully.")

    # Step 3: Check the full validation test collection
    collection_name = "customers_validation_full_test"

    if collection_name in db.list_collection_names():
        print(f"Collection '{collection_name}' already exists.")
        print("Leaving the existing collection unchanged.")
    else:
        db.create_collection(
            collection_name,
            validator=validator,
            validationLevel="strict",
            validationAction="error"
        )
        print(f"Collection '{collection_name}' created with schema validation.")

    collection = db[collection_name]
    print(
        "Documents in full validation collection:",
        collection.count_documents({})
    )

    # Step 4: Prepare a separate automated test collection
    test_collection_name = "customers_validation_script_test"

    if test_collection_name not in db.list_collection_names():
        db.create_collection(
            test_collection_name,
            validator=validator,
            validationLevel="strict",
            validationAction="error"
        )
        print("Created automated validation test collection.")
    else:
        db.command({
            "collMod": test_collection_name,
            "validator": validator,
            "validationLevel": "strict",
            "validationAction": "error"
        })
        print("Updated the automated test collection's validator.")

    test_collection = db[test_collection_name]

    # Step 5: Define a complete, valid sample document
    valid_customer = {
        "age": 35,
        "job": "management",
        "marital": "married",
        "education": "tertiary",
        "default": "no",
        "balance": 1500,
        "housing": "yes",
        "loan": "no",
        "contact": "cellular",
        "day": 15,
        "month": "may",
        "duration": 200,
        "campaign": 1,
        "pdays": -1,
        "previous": 0,
        "poutcome": "unknown",
        "y": "yes"
    }

    # Test 1: Valid document should be accepted
    try:
        test_collection.insert_one(valid_customer)
        print("PASS: Valid customer document was accepted.")
    except Exception as error:
        print("FAIL: Valid customer document was rejected.")
        print(error)

    # Test 2: Invalid target value should be rejected
    invalid_customer = valid_customer.copy()
    invalid_customer["y"] = "maybe"

    try:
        test_collection.insert_one(invalid_customer)
        print("FAIL: Invalid target value was accepted.")
    except Exception:
        print("PASS: Invalid target value was rejected.")

    # Test 3: Missing required field should be rejected
    missing_field_customer = valid_customer.copy()
    del missing_field_customer["education"]

    try:
        test_collection.insert_one(missing_field_customer)
        print("FAIL: Document missing education was accepted.")
    except Exception:
        print("PASS: Missing required field was rejected.")

    # Test 4: Extra field should be rejected
    extra_field_customer = valid_customer.copy()
    extra_field_customer["unexpectedField"] = "test"

    try:
        test_collection.insert_one(extra_field_customer)
        print("FAIL: Document with an extra field was accepted.")
    except Exception:
        print("PASS: Document with an extra field was rejected.")

    print(
        "Documents stored in automated test collection:",
        test_collection.count_documents({})
    )

finally:
    # Always close the MongoDB connection
    client.close()
