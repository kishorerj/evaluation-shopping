from fk_agent_python.agents import discovery_specialist_agent
print(f"Agent name: {discovery_specialist_agent.name}")
try:
    print(f"Parent Agent: {discovery_specialist_agent.parent_agent}")
except AttributeError:
    print("No parent_agent attribute")
except Exception as e:
    print(f"Error accessing parent_agent: {e}")
