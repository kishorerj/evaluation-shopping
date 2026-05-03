import os
from vertexai import Client
from vertexai import types as vertex_types
from google.genai import types as genai_types
from google.genai import errors as genai_errors
import pandas as pd
from dotenv import load_dotenv
from fk_agent_python.agent import runner
import re

# Load environment variables from .env file
load_dotenv()

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")

if not PROJECT_ID or not LOCATION:
    raise ValueError("GOOGLE_CLOUD_PROJECT or GOOGLE_CLOUD_LOCATION not defined in environment or .env file")

print(f"Using Project: {PROJECT_ID}, Location: {LOCATION}")

# Initialize the Vertex AI client
client = Client(project=PROJECT_ID, location=LOCATION)

# Dataset based on eval_set JSON
prompts_df = pd.DataFrame({
    "prompt": [
        "hi",
        "jogging shoes",
        "confortable jogging shoes"
    ],
    "reference": [
        "Hi there! I'm SLAP's shopping assistant. How can I help you today?",
        "What kind of jogging shoes are you looking for? Are you interested in a particular brand, or do you have a specific type of running in mind, like trail running or road running?",
        "Here are some comfortable jogging shoes for you!\n\n### Comfortable Jogging Shoes\nThese options focus on providing a cushioned and supportive experience for your runs.\n<PRODUCT_IDS>[\"SHOE_1\", \"SHOE_2\", \"SHOE_3\", \"SHOE_4\", \"SHOE_5\"]</PRODUCT_IDS>"
    ]
})

print("Running agent inference via runner...")
responses = []
all_tool_calls = []

for query in prompts_df["prompt"]:
    print(f"Query: {query}")
    new_message = genai_types.Content(
        parts=[genai_types.Part(text=query)],
        role="user"
    )
    
    agent_response_text = ""
    tool_calls = []
    session_id = "eval_session"
    user_id = "eval_user"
    
    for event in runner.run(
        user_id=user_id,
        session_id=session_id,
        new_message=new_message
    ):
        # Capture text response
        if event.content :
            for part in event.content.parts:
                if part.text:
                    agent_response_text += part.text
                    
        # Capture tool calls
        try:
            if event.get_function_calls():
                for fc in event.get_function_calls():
                    print(f"  -> Captured Tool Call: {fc.name}")
                    tool_calls.append({
                        "tool_name": fc.name,
                        "parameters": fc.args
                    })
        except AttributeError:
            pass
                    
    print(f"Agent Response: {agent_response_text}\n")
    responses.append(agent_response_text)
    all_tool_calls.append(tool_calls)

prompts_df["response"] = responses
prompts_df["tool_calls"] = all_tool_calls

print("Running evaluation...")
try:
    eval_result = client.evals.evaluate(
        dataset=prompts_df,
        metrics=[
            vertex_types.Metric(name='bleu'),
            vertex_types.Metric(name='rouge_1'),
            vertex_types.RubricMetric.TEXT_QUALITY,
            vertex_types.RubricMetric.QUESTION_ANSWERING_QUALITY,
        ],
        config={"dest": "gs://dual-r/eval_results"}
    )
    
    # View the evaluation results in terminal
    print("\nEvaluation Results:")
    try:
        print(f"Summary Metrics: {eval_result.summary_metrics}")
    except AttributeError:
        print("No summary_metrics attribute")

    print("\nRaw Eval Result:")
    print(eval_result)

except genai_errors.ClientError as e:
    print(f"\n[Caught ClientError] Failed to evaluate some metrics due to server-side parsing issues.")
    
    # Attempt to extract and print the raw input that failed to parse
    error_str = str(e)
    match = re.search(r"Input: ({.*})", error_str, re.DOTALL)
    if match:
        print("\n--- Extracted Raw Assessment Model Response ---")
        print(match.group(1))
        print("-------------------------------------------------")
    else:
        print("\nCould not extract raw input from error message. Full error:")
        print(error_str)
