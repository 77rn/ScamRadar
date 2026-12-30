
from google import genai
from app.config import settings

client = genai.Client(
    api_key=settings.GOOGLE_API_KEY
)

try:
    print("Sending request through Gemini Interactions API...", flush=True)

    interaction = client.interactions.create(
        model=settings.GEMINI_MODEL,
        input="Reply with exactly: Gemini is working."
    )

    print("\nResponse:", interaction.output_text)

except Exception as error:
    print("ERROR TYPE:", type(error).__name__)
    print("ERROR DETAILS:", repr(error))

finally:
    client.close()
