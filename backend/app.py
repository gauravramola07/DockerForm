import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient
from pymongo.errors import ConfigurationError, InvalidURI, PyMongoError

load_dotenv()

app = Flask(__name__)
CORS(app)

MONGO_URI = os.getenv("MONGO_URI")
DATABASE_NAME = os.getenv("MONGO_DATABASE", "item_store")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION", "items")

mongo_client = None


def get_items_collection():
    global mongo_client

    if not MONGO_URI:
        raise RuntimeError("MONGO_URI is not configured.")

    if not MONGO_URI.startswith(("mongodb://", "mongodb+srv://")):
        raise RuntimeError("MONGO_URI must start with mongodb:// or mongodb+srv://.")

    if mongo_client is None:
        mongo_client = MongoClient(MONGO_URI)

    database = mongo_client[DATABASE_NAME]
    return database[COLLECTION_NAME]


@app.get("/api/health")
def health_check():
    return jsonify({"status": "ok"}), 200


@app.post("/api/items")
def create_item():
    data = request.get_json(silent=True) or {}
    required_fields = ["itemName", "itemId", "itemUuid", "itemHash"]
    missing_fields = [
        field for field in required_fields if not str(data.get(field, "")).strip()
    ]

    if missing_fields:
        return jsonify({
            "error": f"Missing required fields: {', '.join(missing_fields)}"
        }), 400

    item = {
        "itemName": data["itemName"].strip(),
        "itemId": data["itemId"].strip(),
        "itemUuid": data["itemUuid"].strip(),
        "itemHash": data["itemHash"].strip(),
        "createdAt": datetime.now(timezone.utc),
    }

    try:
        result = get_items_collection().insert_one(item)
    except RuntimeError as error:
        return jsonify({"error": str(error)}), 500
    except (ConfigurationError, InvalidURI) as error:
        return jsonify({"error": str(error)}), 500
    except PyMongoError:
        return jsonify({"error": "Unable to save item to MongoDB Atlas."}), 500

    return jsonify({
        "message": "Item saved to MongoDB Atlas.",
        "id": str(result.inserted_id),
    }), 201


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
