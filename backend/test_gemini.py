import asyncio
import time

from app.services.llm_service import get_chat_model


async def main():
    print("Initializing Gemini...", flush=True)

    model = get_chat_model()

    print("Sending simple request...", flush=True)

    start = time.time()

    try:
        response = await asyncio.wait_for(
            model.ainvoke("Reply with exactly: Gemini is working."),
            timeout=30
        )

        print("\nResponse:", response.content)
        print("Time taken:", round(time.time() - start, 2), "seconds")

    except asyncio.TimeoutError:
        print("Gemini timed out after 30 seconds.")

    except Exception as error:
        print("Gemini error:", repr(error))


if __name__ == "__main__":
    asyncio.run(main())