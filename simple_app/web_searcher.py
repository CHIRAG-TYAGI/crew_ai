import os
from typing import List, Dict
import requests
from dotenv import load_dotenv
import json

class WebSearcher:
    def __init__(self):
        # Use the API key directly for testing
        self.api_key = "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"
        print("[DEBUG] Current working directory:", os.getcwd())
        
        if not self.api_key:
            raise ValueError("Tavily API key not found in environment variables")
        
        # Only show the first few characters of the API key for security
        masked_key = f"{self.api_key[:8]}..." if self.api_key else None
        print(f"[DEBUG] Initialized WebSearcher with API key: {masked_key}")
        # Verify API key on initialization
        self.verify_api_key()

    def verify_api_key(self):
        """Verify the API key is valid by making a test request"""
        try:
            url = "https://api.tavily.com/search"
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            print(f"[DEBUG] API key length: {len(self.api_key)}")
            print(f"[DEBUG] API key prefix: {self.api_key[:8] if self.api_key else None}")
            print(f"[DEBUG] Headers: {json.dumps({'Authorization': f'Bearer ***'})}")
            
            data = {
                "query": "test",
                "max_results": 1
            }
            print(f"[DEBUG] Making POST request to: {url}")
            print(f"[DEBUG] Request data: {json.dumps(data)}")
            response = requests.post(url, headers=headers, json=data)
            print(f"[DEBUG] API key verification status code: {response.status_code}")
            print(f"[DEBUG] Response headers: {dict(response.headers)}")
            
            if response.status_code == 401:
                raise ValueError(f"Invalid API key. Response: {response.text}")
            response.raise_for_status()
            print("[DEBUG] API key verified successfully")
        except Exception as e:
            print(f"[ERROR] API key verification failed: {str(e)}")
            raise

    def search(self, query: str, max_results: int = 3) -> List[Dict]:
        """
        Perform a web search using Tavily API
        """
        url = "https://api.tavily.com/search"
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            "query": query,
            "search_depth": "advanced",
            "max_results": max_results,
            "include_answer": True,
            "include_raw_content": True,
            "include_domains": [],
            "exclude_domains": []
        }
        
        try:
            print("[DEBUG] Making request to Tavily API...")
            print(f"[DEBUG] Request URL: {url}")
            print(f"[DEBUG] Request data: {json.dumps(data)}")
            
            response = requests.post(url, headers=headers, json=data)
            print(f"[DEBUG] Response status code: {response.status_code}")
            
            if response.status_code == 401:
                print("[ERROR] Authentication failed. Please check your API key.")
                if hasattr(response, 'text'):
                    print(f"[ERROR] Response text: {response.text}")
                return []
            
            response.raise_for_status()
            results = response.json()
            
            if 'results' not in results:
                print(f"[WARNING] Unexpected response format: {json.dumps(results)}")
                print(f"[DEBUG] Raw response: {response.text}")
                return []
            
            print(f"[DEBUG] Successfully retrieved {len(results.get('results', []))} results")
            return results.get("results", [])
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Request failed: {str(e)}")
            if hasattr(e, 'response') and e.response:
                print(f"[ERROR] Response content: {e.response.text}")
            return []
        except Exception as e:
            print(f"[ERROR] Unexpected error: {str(e)}")
            return []
