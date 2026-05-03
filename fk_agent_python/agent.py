import os
import pathlib
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool
from google.adk.tools.agent_tool import AgentTool
from google.adk.apps import App
from google.adk.apps.compaction import EventsCompactionConfig
from google.adk import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.genai import types
from dotenv import load_dotenv

from .tools import get_user_preferences
from .agents import discovery_specialist_agent, product_details_agent, weather_agent

load_dotenv()

PROMPTS_DIR = pathlib.Path(__file__).parent / "prompts"

def load_prompt(filename: str) -> str:
    with open(PROMPTS_DIR / filename, "r", encoding="utf-8") as f:
        return f.read()

MODEL_NAME = "gemini-2.5-flash"

# Define common config for all agents (No Thinking Budget)
config_no_thinking = types.GenerateContentConfig(
    thinking_config=types.GenerationConfigThinkingConfig(
        thinking_budget=0
    )
)

# Apply to sub-agents imported from other modules
discovery_specialist_agent.generate_content_config = config_no_thinking
product_details_agent.generate_content_config = config_no_thinking
weather_agent.generate_content_config = config_no_thinking

session_orchestrator = LlmAgent(
    name="session_orchestrator",
    model=MODEL_NAME,
    description=(
        "**Purpose:** Own the conversation flow, apply personalization, and route each user request to the correct specialist.\n\n"
        "**Use this agent for:**\n"
        "- First user message and general session management\n"
        "- Intent classification (discovery vs product-specific vs general chat)\n"
        "- Pulling user memory at shopping start and passing context forward\n"
        "- Clarifying only when request is too broad (for example: \"shoes\")\n\n"
        "**Route to DiscoverySpecialist when:**\n"
        "- User wants options, recommendations, browsing, \"best/latest/trending\", or filtered discovery\n\n"
        "**Route to ProductDetailsAgent when:**\n"
        "- User asks about a specific product\n"
        "- User asks specs/offers/delivery/stock/warranty/EMI\n"
        "- User asks comparisons or references prior results (\"first one\", \"blue one\")\n\n"
        "**Route to weather_agent when:**\n"
        "- User asks about weather or conditions in a location\n\n"
        "**Do not use this agent for:**\n"
        "- Catalog search, price retrieval, delivery checks, or detailed product specs\n\n"
        "**Behavior constraints:**\n"
        "- Concise, mobile-first responses\n"
        "- Never expose tools/agents/internal process\n"
        "- Never ask for internal IDs"
    ),
    instruction=load_prompt("orchestrator_v1.txt"),
    tools=[
        FunctionTool(func=get_user_preferences)
    ],
    sub_agents=[discovery_specialist_agent, product_details_agent, weather_agent]
)

# Create the ADK App with session compaction
adk_app = App(
    name="fk_agent_python",
    root_agent=session_orchestrator,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=5,
        overlap_size=1
    )
)

# Create the Runner
session_service = InMemorySessionService()
runner = Runner(
    app=adk_app,
    session_service=session_service,
    auto_create_session=True
)

# Expose root_agent for ADK web server
root_agent = session_orchestrator

def main():
    print(f"Welcome to the session_orchestrator (Running via ADK Runner)")
    print("Type 'quit' to exit.")
    
    user_id = "user_123"
    session_id = "new_session_001" 
    is_first_message = True
    turn_count = 0
    
    while True:
        turn_count += 1
        print(f"[Orchestrator] Starting turn: {turn_count}")
        user_input = input("\nYou > ")
        if user_input.strip().lower() == "quit":
            break
        if not user_input.strip():
            continue
            
        full_input = user_input
        if is_first_message:
            full_input = f"[User Context: Name=kishore, Pincode=560043] {user_input}"
            is_first_message = False
            
        # Create the structured message content expected by the runner
        new_message = types.Content(
            parts=[types.Part(text=full_input)],
            role="user"
        )
        
        # runner.run yields Events. We iterate over them to find the text response.
        for event in runner.run(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):
            # Look for content emitted by the orchestrator
            if event.content and event.author == "session_orchestrator":
                for part in event.content.parts:
                    if part.text:
                        print(f"\nOrchestrator > {part.text}\n")

if __name__ == "__main__":
    main()
