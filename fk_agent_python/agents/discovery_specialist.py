import pathlib
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool
from google.adk.tools.agent_tool import AgentTool
from ..tools import (
    search_products,
    find_similar_discovery,
    web_search
)
from .product_details import product_details_agent

PROMPTS_DIR = pathlib.Path(__file__).parent.parent / "prompts"

def load_prompt(filename: str) -> str:
    with open(PROMPTS_DIR / filename, "r", encoding="utf-8") as f:
        return f.read()

MODEL_NAME = "gemini-2.5-flash"

discovery_specialist_agent = LlmAgent(
    name="discovery_specialist_agent",
    model=MODEL_NAME,
    description=(
        "**Purpose:** Turn user shopping intent into a high-quality, diverse, trustworthy product slate.\n\n"
        "**Use this agent for:**\n"
        "- Category discovery and shortlisting\n"
        "- Multi-category requests (search each category separately)\n"
        "- Budget/brand/style/use-case filtering\n"
        "- \"More like this\" discovery expansion\n"
        "- Fresh searches when filters change\n\n"
        "**Core quality rules:**\n"
        "- Prioritize relevance and trust over volume\n"
        "- Default to branded mid-to-premium options unless user asks budget\n"
        "- Enforce hard filters: category, brand, spec, and price ceiling\n"
        "- Keep diversity across brands for broad queries\n"
        "- Use external web fallback only when internal results are weak or recency/trends matter\n\n"
        "**Do not use this agent for:**\n"
        "- Deep product comparisons\n"
        "- Detailed spec/delivery/offer questions on specific products\n\n"
        "**Behavior constraints:**\n"
        "- Return concise themed groups with valid product IDs only\n"
        "- No invented IDs, no duplicate IDs\n"
        "- Never expose tools/agents/internal process"
    ),
    instruction=load_prompt("discovery_v8.txt"),
    tools=[
        FunctionTool(func=search_products),
        FunctionTool(func=find_similar_discovery),
        FunctionTool(func=web_search)
    ]
)
