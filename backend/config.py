import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    SCRAPING_ENABLED = os.getenv("SCRAPING_ENABLED", "true").lower() == "true"
    MAX_SCRAPING_RESULTS = int(os.getenv("MAX_SCRAPING_RESULTS", 5))