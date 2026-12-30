
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings


def get_chat_model():
    if not settings.GOOGLE_API_KEY:
        raise ValueError("Google API key is not configured.")

    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        api_key=settings.GOOGLE_API_KEY
        #temperature=0
    )
