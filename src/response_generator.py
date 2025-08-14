import os
from typing import List, Dict
import requests
from dotenv import load_dotenv

class ResponseGenerator:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key not found in environment variables")

    def generate_response(self, query: str, context: List[str]) -> str:
        """
        Generate a response using the Groq LLM API
        """
        url = "https://api.groq.com/v1/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Prepare context and prompt
        formatted_context = "\n".join(context)
        prompt = f"""
        Based on the following context and query, generate a comprehensive and accurate response.
        
        Context:
        {formatted_context}
        
        Query:
        {query}
        
        Response:
        """
        
        data = {
            "model": "llama3-8b",
            "prompt": prompt,
            "max_tokens": 1000,
            "temperature": 0.7
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result.get("choices", [{}])[0].get("text", "").strip()
        except requests.exceptions.RequestException as e:
            print(f"Error generating response: {e}")
            return "I apologize, but I encountered an error while generating the response."
