from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from models import StudentGoal 
from dotenv import load_dotenv

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)
structured_llm = llm.with_structured_output(StudentGoal)

def process_request(user_input: str, history: list = []):
    system_instruction = "You are an educational assistant. Fill the StudentGoal model. If info is missing, ask a question."
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_instruction),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{user_input}")
    ])
    
    chain = prompt | structured_llm
    goal = chain.invoke({"user_input": user_input, "chat_history": history})
    return goal