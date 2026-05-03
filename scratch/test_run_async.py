import asyncio
import traceback
from fk_agent_python.agent import session_orchestrator

async def main():
    print("Calling run_async as generator...")
    try:
        async for chunk in session_orchestrator.run_async("hi"):
            print(f"Chunk: {chunk}")
            break
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

asyncio.run(main())
