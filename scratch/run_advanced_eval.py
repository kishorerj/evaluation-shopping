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

# Dataset with prompts, references, and expected tool calls
prompts_df = pd.DataFrame({
    "prompt": [
        "hi",
        "jogging shoes",
        "comfortable jogging shoes"
    ],
    "reference": [
        "Hi there! I'm SLAP's shopping assistant. How can I help you today?",
        "What kind of jogging shoes are you looking for? Are you interested in a particular brand, or do you have a specific type of running in mind, like trail running or road running?",
        "Here are some comfortable jogging shoes for you!\n\n### Comfortable Jogging Shoes\nThese options focus on providing a cushioned and supportive experience for your runs.\n<PRODUCT_IDS>[\"SHOE_1\", \"SHOE_2\", \"SHOE_3\", \"SHOE_4\", \"SHOE_5\"]</PRODUCT_IDS>"
    ],
    "tool_calls": [
        [],  # For "hi", no tools expected
        [],  # For "jogging shoes", we expect clarification, no tools
        [    # For "comfortable jogging shoes"
            {
                "tool_name": "transfer_to_agent",
                "parameters": {
                    "agent_name": "discovery_specialist_agent"
                }
            },
            {
                "tool_name": "search_products",
                "parameters": {
                    "primary_query": "comfortable jogging shoes",
                    "queries": [
                        "cushioned running shoes",
                        "daily jogging shoes",
                        "Nike jogging shoes",
                        "Adidas jogging shoes",
                        "lightweight running shoes"
                    ],
                    "top_n": 25,
                    "min_price": 4000,
                    "max_price": 10000,
                    "skip_same_group": True
                }
            }
        ]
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
                    
        # Capture tool calls in the complex structure expected by the API
        try:
            if event.get_function_calls():
                for fc in event.get_function_calls():
                    author_name = getattr(event, 'author', 'session_orchestrator')
                    print(f"  -> Captured Tool Call: {fc.name}")
                    tool_calls.append({
                        "author": author_name,
                        "content": {
                            "parts": [
                                {
                                    "function_call": {
                                        "name": fc.name,
                                        "args": fc.args
                                    }
                                }
                            ],
                            "role": "model"
                        }
                    })
        except AttributeError:
            pass
                    
    print(f"Agent Response: {agent_response_text}\n")
    responses.append(agent_response_text)
    all_tool_calls.append(tool_calls)

prompts_df["response"] = responses
prompts_df["intermediate_events"] = all_tool_calls

# Custom Python Evaluation for Tool Trajectory
def calculate_tool_accuracy(actual_events, expected_calls):
    actual_normalized = []
    for event in actual_events:
        try:
            parts = event.get("content", {}).get("parts", [])
            for part in parts:
                fc = part.get("function_call")
                if fc:
                    actual_normalized.append({
                        "tool_name": fc.get("name"),
                        "parameters": fc.get("args")
                    })
        except Exception:
            pass
            
    if len(actual_normalized) != len(expected_calls):
        return 0.0
        
    matches = 0
    for act, exp in zip(actual_normalized, expected_calls):
        if act["tool_name"] == exp["tool_name"] and act["parameters"] == exp["parameters"]:
            matches += 1
            
    return matches / len(expected_calls) if expected_calls else 1.0 if not actual_normalized else 0.0

print("\n--- Custom Tool Trajectory Evaluation ---")
tool_scores = []
for idx, row in prompts_df.iterrows():
    score = calculate_tool_accuracy(row["intermediate_events"], row["tool_calls"])
    tool_scores.append(score)
    print(f"Case {idx} ('{row['prompt']}'): Tool Accuracy = {score}")

print(f"Mean Tool Trajectory Accuracy: {sum(tool_scores) / len(tool_scores)}")
print("-----------------------------------------\n")

print("Running evaluation...")
try:
    eval_result = client.evals.evaluate(
        dataset=prompts_df,
        metrics=[
            vertex_types.Metric(name='bleu'),
            vertex_types.Metric(name='rouge_1'),
            vertex_types.RubricMetric.TEXT_QUALITY,
            vertex_types.RubricMetric.QUESTION_ANSWERING_QUALITY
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
