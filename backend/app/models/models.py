
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openrouter import ChatOpenRouter

load_dotenv()

def models(model_name: str, temperature: float = 0, provider: str = "google"):
    """
    Factory function to initialize chat models from Google or OpenRouter.
    """
    provider = provider.lower()
    
    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables.")
        return ChatOpenRouter(
            model=model_name,
            temperature=temperature,
            api_key=api_key
        )
    elif provider == "google":
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        return ChatGoogleGenerativeAI(
            model=model_name,
            temperature=temperature,
            google_api_key=api_key
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}. Use 'google' or 'openrouter'.")