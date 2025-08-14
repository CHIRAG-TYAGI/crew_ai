import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

class WebSearcher:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("TAVILY_API_KEY")
        if not self.api_key:
            raise ValueError("Tavily API key not found in environment variables")

    def search(self, query: str, max_results: int = 5) -> List[Dict]:
        """
        Perform a web search using Tavily API
        """
        url = "https://api.tavily.com/search"
        params = {
            "api_key": self.api_key,
            "query": query,
            "max_results": max_results
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            results = response.json()
            return results.get("results", [])
        except requests.exceptions.RequestException as e:
            print(f"Error performing web search: {e}")
            return []
