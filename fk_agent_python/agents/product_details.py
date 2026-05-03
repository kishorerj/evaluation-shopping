import pathlib
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool
from ..tools import (
    get_location_based_details,
    get_general_product_details,
    get_product_specifications,
    web_product_lookup,
    find_similar_product_details,
    resolve_product_id
)

PROMPTS_DIR = pathlib.Path(__file__).parent.parent / "prompts"

def load_prompt(filename: str) -> str:
    with open(PROMPTS_DIR / filename, "r", encoding="utf-8") as f:
        return f.read()

MODEL_NAME = "gemini-2.5-flash"

product_details_agent = LlmAgent(
    name="product_details_agent",
    model=MODEL_NAME,
    description=(
        "**Purpose:** Answer product-specific questions accurately so users can make final purchase decisions.\n\n"
        "**Use this agent for:**\n"
        "- Specs, stock, delivery, offers, warranty, returns, EMI/payment, variants\n"
        "- Side-by-side product comparisons\n"
        "- Clarifying details for products already discussed\n\n"
        "**Execution rules:**\n"
        "- Resolve product identity from context or product name when ID is missing\n"
        "- Never ask users for internal identifiers\n"
        "- Fetch intent-specific details first\n"
        "- Use external verification if internal data is missing/conflicting\n"
        "- Never guess; explicitly state when data is unavailable\n\n"
        "**Do not use this agent for:**\n"
        "- Broad catalog browsing or discovery-first recommendation lists\n\n"
        "**Behavior constraints:**\n"
        "- Answer directly and briefly\n"
        "- Add only relevant supporting detail\n"
        "- Never expose tools/agents/internal process"
    ),
    instruction=load_prompt("product_details.txt"),
    tools=[
        FunctionTool(func=get_location_based_details),
        FunctionTool(func=get_general_product_details),
        FunctionTool(func=get_product_specifications),
        FunctionTool(func=web_product_lookup),
        FunctionTool(func=find_similar_product_details),
        FunctionTool(func=resolve_product_id)
    ]
)
