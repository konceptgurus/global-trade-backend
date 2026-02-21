from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import firebase_admin
from firebase_admin import credentials, firestore
import os

app = FastAPI()

# Allow Flutter requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Firebase (using environment variable)
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()


@app.get("/")
def root():
    return {"status": "Backend running"}


@app.get("/search")
def search(product: str):
    product = product.lower()

    docs = db.collection("us_tariffs").stream()

    results = []
    for doc in docs:
        data = doc.to_dict()
        if product in data.get("description", "").lower():
            results.append({
                "hs10": data.get("hs10"),
                "description": data.get("description"),
                "general_rate": data.get("general_rate"),
            })

        if len(results) >= 40:
            break

    return results