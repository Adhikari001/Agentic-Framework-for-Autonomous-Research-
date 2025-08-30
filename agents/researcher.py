# agents/researcher.py

import os
import requests
from dotenv import load_dotenv
from typing import List

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")


def run_researcher_agent(queries: List[str], num_results: int = 5):
    if not GOOGLE_API_KEY or not GOOGLE_CSE_ID:
        raise ValueError("Missing Google API key or CSE ID.")

    search_url = "https://www.googleapis.com/customsearch/v1"
    links = []
    params = {
            "key": GOOGLE_API_KEY,
            "cx": GOOGLE_CSE_ID,
            "q": '`',
            "num": num_results
        }
    for query in queries:
        params["q"] = query

        print(f"[INFO] Running Researcher Agent for query: {query} with {num_results} results")
        response = requests.get(search_url, params=params)
        if response.status_code != 200:
            raise Exception(f"Google Search API Error: {response.status_code} - {response.text}")

        results = response.json()
        
        for item in results.get("items", []):
            links.append({
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet", "")
            })
    print(f"[INFO] Retrieved {len(links)} links from Google Search.")
    return links
