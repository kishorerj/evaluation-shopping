import os
from vertexai import Client
from vertexai import types
import pandas as pd
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

if not PROJECT_ID or not LOCATION:
    raise ValueError("GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_LOCATION not defined in environment or .env file")

print(f"Using Project: {PROJECT_ID}, Location: {LOCATION}")

# Initialize the Vertex AI client
client = Client(project=PROJECT_ID, location=LOCATION)

# Create an evaluation dataset
prompts_df = pd.DataFrame({
    "prompt": [
        "Write a simple story about a dinosaur",
        "Generate a poem about Vertex AI",
    ],
})

print("Running inference...")
# Get responses from the model
eval_dataset = client.evals.run_inference(model="gemini-2.5-flash", src=prompts_df)

print("Running evaluation...")
# Define the evaluation metrics and run the evaluation job
eval_result = client.evals.evaluate(
    dataset=eval_dataset,
    metrics=[types.RubricMetric.GENERAL_QUALITY]
)

# View the evaluation results
print("\nEvaluation Results:")
eval_result.show()
