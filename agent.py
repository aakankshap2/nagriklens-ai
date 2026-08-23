import os

from google import genai
from google.cloud import firestore
from google.cloud.firestore_v1.vector import Vector
from google.cloud.firestore_v1.base_vector_query import DistanceMeasure


PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("PROJECT_ID")

if not PROJECT_ID:
    raise RuntimeError("Google Cloud project ID was not found.")


db = firestore.Client(project=PROJECT_ID)

client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location="us-central1"
)


def search_services(question, limit=3):
    """Find the most relevant government services for a citizen's question."""

    result = client.models.embed_content(
        model="text-embedding-005",
        contents=question
    )

    query_vector = Vector(result.embeddings[0].values)

    query = db.collection("services").find_nearest(
        vector_field="embedding",
        query_vector=query_vector,
        distance_measure=DistanceMeasure.COSINE,
        limit=limit,
        distance_result_field="vector_distance"
    )

    results = query.stream()

    services = []

    for document in results:
        data = document.to_dict()
        services.append(data)

    return services


def generate_response(question):
    """Generate a grounded citizen-friendly response using retrieved services."""

    services = search_services(question, limit=3)

    if not services:
        return "I could not find a relevant service in the available knowledge base."

    context_parts = []

    for service in services:
        context_parts.append(
            f"""
Service: {service.get('name')}
Category: {service.get('category')}
Target Group: {service.get('target_group')}
Eligibility: {service.get('eligibility')}
Required Documents: {service.get('documents')}
Benefits: {service.get('benefits')}
Steps: {service.get('steps')}
Source: {service.get('source')}
"""
        )

    context = "\n---\n".join(context_parts)

    prompt = f"""
You are NagrikLens AI, a responsible citizen-service assistant.

The user asked:
{question}

Below is information retrieved from the NagrikLens knowledge base:

{context}

Your job is to give a clear, useful response.

Follow these rules:
1. Only use information contained in the retrieved context.
2. Do not invent government schemes, eligibility rules, documents, deadlines, or links.
3. Clearly distinguish between likely eligibility and confirmed eligibility.
4. Identify potentially missing documents when the context supports it.
5. Give practical next steps.
6. Mention that requirements should be verified with the relevant official government authority.
7. If the retrieved information does not answer the question, say so honestly.

Format the response as:

### Potential Services

### Eligibility

### Documents You May Need

### Possible Service Gaps

### Next Steps

### Verification
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text