
import pandas as pd
# pyrefly: ignore[missing-import]
from pymongo import ASCENDING
from config import get_database, COLLECTION_NAME

DATASET_PATH = "data/bank-full.csv"


def import_data():
    client = None

    try:
        client, db = get_database()
        collection = db[COLLECTION_NAME]

        df = pd.read_csv(DATASET_PATH, sep=";")

        records = df.to_dict(orient="records")

        collection.create_index(
            [("age", ASCENDING), ("balance", ASCENDING),
             ("job", ASCENDING), ("y", ASCENDING)],
            name="customer_import_lookup"
        )

        collection.delete_many({})

        batch_size = 1000

        for start in range(0, len(records), batch_size):
            batch = records[start:start + batch_size]
            collection.insert_many(batch)

        print("Dataset imported successfully!")
        print("Database:", db.name)
        print("Collection:", COLLECTION_NAME)
        print("Records in CSV:", len(records))
        print("Records in MongoDB:", collection.count_documents({}))

        print("\nSample document:")
        print(collection.find_one({}, {"_id": 0}))

    except Exception as error:
        print("Import failed:", error)

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    import_data()