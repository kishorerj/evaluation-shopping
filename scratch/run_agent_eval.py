import os
from vertexai import Client
from vertexai import types
import pandas as pd
from dotenv import load_dotenv
from fk_agent_python.agent import session_orchestrator

# Load environment variables from .env file
load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

if not PROJECT_ID or not LOCATION:
    raise ValueError("GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_LOCATION not defined in environment or .env file")

print(f"Using Project: {PROJECT_ID}, Location: {LOCATION}")

# Initialize the Vertex AI client
client = Client(project=PROJECT_ID, location=LOCATION)

# Create a dataset with proper user queries for the shopping assistant
queries = [
    "Hi, I'm looking for some new running shoes.",
    "Can you show me some casual shirts for summer?",
    "I want to buy a premium smartphone, maybe an iPhone.",
    "What is the difference between OLED and QLED TVs?",
    "What's the weather like in Bangalore today?"
]

prompts_df = pd.DataFrame({"prompt": queries})

print("Running agent inference manually...")
responses = []
for query in prompts_df["prompt"]:
    print(f"Query: {query}")
    # Call the orchestrator agent
    response = session_orchestrator.run(query)
    print(f"Agent Response: {response.text}\n")
    responses.append(response.text)

# Add responses to the DataFrame
prompts_df["response"] = responses

print("Running evaluation...")
# Define the evaluation metrics and run the evaluation job
# We pass the DataFrame directly as the dataset
eval_result = client.evals.evaluate(
    dataset=prompts_df,
    metrics=[types.RubricMetric.GENERAL_QUALITY]
)

# View the evaluation results
print("\nEvaluation Results:")
eval_result.show()
