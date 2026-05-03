import os
from vertexai import Client
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

client = Client(project=PROJECT_ID, location=LOCATION)

print(f"Evals methods: {dir(client.evals)}")
