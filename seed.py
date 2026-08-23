import json
import os

from google import genai
from google.cloud import firestore
from google.cloud.firestore_v1.vector import Vector


PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("PROJECT_ID")

if not PROJECT_ID:
    raise RuntimeError("Google Cloud project ID was not found.")

db = firestore.Client(project=PROJECT_ID)

client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location="us-central1"
)

with open("services.json", "r", encoding="utf-8") as f:
    services = json.load(f)

collection = db.collection("services")

for service in services:
    text = f"""
Service: {service["name"]}
Category: {service["category"]}
Target Group: {service["target_group"]}
Eligibility: {", ".join(service["eligibility"])}
Documents: {", ".join(service["documents"])}
Benefits: {service["benefits"]}
Steps: {", ".join(service["steps"])}
Source: {service["source"]}
"""

    result = client.models.embed_content(
        model="text-embedding-005",
        contents=text
    )

    embedding = result.embeddings[0].values

    collection.document(service["id"]).set({
        **service,
        "embedding": Vector(embedding)
    })

    print(f"Added: {service['name']}")

print("\nSuccessfully seeded NagrikLens knowledge base!")