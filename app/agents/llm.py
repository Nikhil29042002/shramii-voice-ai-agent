"""Optional language model selection. With no API key, all agents stay in demo mode."""
from app.config import settings


def get_chat_model():
    if settings.gemini_api_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=settings.gemini_api_key, temperature=0)
        except ImportError:
            return None
    if settings.groq_api_key:
        try:
            from langchain_groq import ChatGroq
            return ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key, temperature=0)
        except ImportError:
            return None
    return None


def provider_mode() -> str:
    return "gemini" if settings.gemini_api_key else "groq" if settings.groq_api_key else "deterministic demo"
