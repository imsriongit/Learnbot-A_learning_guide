import os
import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from parser import process_request
from librarian import curate_learning_path
from database import save_syllabus, get_user_history
import sqlite3

db_dir = "/app/data" if os.path.exists("/app/data") else "data"
db_path = os.path.join(db_dir, "learnbot.db")

def get_db_connection():
    if not os.path.exists(os.path.dirname(db_path)):
        os.makedirs(os.path.dirname(db_path))
    return sqlite3.connect(db_path)
load_dotenv()

app = FastAPI(title="LearnBot API")

class ChatRequest(BaseModel):
    message: str
    history: list = []

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        goal = process_request(request.message, request.history[-2:])
        
        if goal.status == "INCOMPLETE":
            return {"type": "question", "content": goal.clarification_question}
        
        syllabus_text = curate_learning_path(goal)
        
        return {"type": "syllabus", "content": syllabus_text}

    except Exception as e:
        print(f"!!! BACKEND ERROR !!!: {type(e).__name__} - {e}")
        return {"type": "question", "content": "The AI is resetting. Please try again in 10 seconds."}

@app.post("/register")
async def register(request: dict):
    username = request.get("username")
    password = request.get("password") # In a real app, use password hashing!
    try:
        conn = sqlite3.connect("learnbot.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return {"status": "success"}
    except:
        raise HTTPException(status_code=400, detail="Username already exists")

@app.post("/login")
async def login(request: dict):
    conn = sqlite3.connect("learnbot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ? AND password = ?", 
                   (request.get("username"), request.get("password")))
    user = cursor.fetchone()
    if user:
        return {"status": "success", "user_id": user[0]}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    # ... your existing logic ...
    goal = process_request(request.message, request.history)
    if goal.status == "COMPLETE":
        syllabus_text = curate_learning_path(goal)
        # SAVE TO DB if user_id is provided
        if hasattr(request, 'user_id') and request.user_id:
            save_syllabus(request.user_id, goal.topic, syllabus_text)
        return {"type": "syllabus", "content": syllabus_text}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)