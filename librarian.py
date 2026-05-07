from langchain_google_genai import ChatGoogleGenerativeAI
from search_engine import fetch_resources
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)

def curate_learning_path(goal_data):
    raw_results = fetch_resources(goal_data.topic, goal_data.experience_level, "")
    
    system_prompt = f"Create a Markdown syllabus for {goal_data.topic} at {goal_data.experience_level} level using these links: {raw_results}"
    
    response = llm.invoke(system_prompt)
    
    return response.content