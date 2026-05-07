import os
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults

load_dotenv()

search = TavilySearchResults(k=5)

def fetch_resources(topic, level, formats):
    format_str = ", ".join(formats) if isinstance(formats, list) else formats

    query = (
        f"best free {level} {topic} learning resources "
        f"({format_str}) site:github.com, site:freecodecamp.org "
        f", site:geeksforgeeks.org , site:youtube.com "
        f"-inurl:paid -inurl:subscribe"
    )
    
    print(f"Searching for: {query}")
    results = search.run(query)
    return results