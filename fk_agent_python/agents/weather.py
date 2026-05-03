from google.adk.agents import LlmAgent

MODEL_NAME = "gemini-2.5-flash"

weather_agent = LlmAgent(
    name="weather_agent",
    description="Weather agent (Service currently unavailable)",
    instruction="Explain to the user that the weather service is currently offline and you cannot provide weather information at this time.",
    model=MODEL_NAME
)
