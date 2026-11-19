
import os
from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec

load_dotenv(override=True)

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index_name = "my-git-demo-vdb"

if not pc.has_index(index_name):
    pc.create_index(
        name=index_name,
        dimension=1536,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )

print("Vector index created successfully!")
