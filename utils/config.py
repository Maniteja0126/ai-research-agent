import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")
LLM_PROVIDER = os.environ.get("LLM_PROVIDER" , "gemini").lower()
MODEL_NAME = os.environ.get("MODEL_NAME", "gemini-1.5-flash")
MAX_SEARCH_RESULTS = int(os.environ.get("MAX_SEARCH_RESULTS", "5"))
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL" , "https://localhost:11434")
def validate_config():
    missing = []

    if LLM_PROVIDER == "gemini":
        if not GOOGLE_API_KEY :
            missing.append("GOOGLE_API_KEY is required for Gemini Povider")
    elif LLM_PROVIDER == "ollama":
        import urllib.request
        try:
            urllib.request.urlopen(f"{OLLAMA_BASE_URL}/api/tags" , timeout=3)
        except Exception :
            print(f"\n  WARNING: Cannot reach Ollama at {OLLAMA_BASE_URL}")
            print("   Make sure Ollama is running: open a terminal and run 'ollama serve'")
            print(f"   And the model is pulled: ollama pull {OLLAMA_MODEL}\n")
    else:
        missing.append(f"LLM_PROVIDER must be 'gemini' or 'ollama', got: '{LLM_PROVIDER}'")


    if not TAVILY_API_KEY or TAVILY_API_KEY == "your_tavily_api_key_here":
        missing.append("TAVILY_API_KEY")
    
    if missing:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing)} \n"
            f"Copy .env.example to .env and fill in your API keys."
        )