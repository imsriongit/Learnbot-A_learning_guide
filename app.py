import streamlit as st
import requests
import re
import sqlite3
import json
from datetime import datetime
import os
import sqlite3
db_dir = "/app/data" if os.path.exists("/app/data") else "data"
db_path = os.path.join(db_dir, "learnbot.db")

def get_db_connection():
    
    if not os.path.exists(os.path.dirname(db_path)):
        os.makedirs(os.path.dirname(db_path))
    return sqlite3.connect(db_path)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

#PAGE CONFIGURATION
st.set_page_config(
    page_title="LearnBot LMS",
    layout="wide"
)

#CLEAN UI
st.markdown("""
    <style>
        .stTabs [data-baseweb="tab-list"] { gap: 24px; }
        .stTabs [data-baseweb="tab"] { height: 50px; background-color: transparent; border: none; }
        .stTabs [aria-selected="true"] { background-color: #f0f2f6; font-weight: bold; }
        [data-testid="stSidebar"] { background-color: #f8f9fa; }
    </style>
""", unsafe_allow_html=True)

#DB
def init_db():
    conn = sqlite3.connect("learnbot.db")
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, name TEXT)')
    cursor.execute('''CREATE TABLE IF NOT EXISTS sessions 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, chat_name TEXT, 
                       messages TEXT, tasks TEXT, last_updated TEXT)''')
    conn.commit()
    conn.close()

def save_to_db(email, chat_name, messages, tasks):
    conn = sqlite3.connect("learnbot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM sessions WHERE email=? AND chat_name=?", (email, chat_name))
    exists = cursor.fetchone()
    
    msg_json = json.dumps(messages)
    task_json = json.dumps(tasks)
    timestamp = datetime.now().isoformat()
    
    if exists:
        cursor.execute("UPDATE sessions SET messages=?, tasks=?, last_updated=? WHERE id=?", 
                       (msg_json, task_json, timestamp, exists[0]))
    else:
        cursor.execute("INSERT INTO sessions (email, chat_name, messages, tasks, last_updated) VALUES (?,?,?,?,?)",
                       (email, chat_name, msg_json, task_json, timestamp))
    conn.commit()
    conn.close()

def load_user_data(email):
    conn = sqlite3.connect("learnbot.db")
    cursor = conn.cursor()
    cursor.execute("SELECT chat_name, messages, tasks FROM sessions WHERE email=?", (email,))
    rows = cursor.fetchall()
    conn.close()
    data = {}
    for row in rows:
        data[row[0]] = {"messages": json.loads(row[1]), "tasks": json.loads(row[2])}
    return data

init_db()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "chat_sessions" not in st.session_state:
    st.session_state.chat_sessions = {"Fresh Roadmap": {"messages": [], "tasks": []}}
if "current_chat" not in st.session_state:
    st.session_state.current_chat = "Fresh Roadmap"

if not st.session_state.authenticated:
    st.markdown("<style>[data-testid='stSidebar'] {display: none;}</style>", unsafe_allow_html=True)
    
    _, center_col, _ = st.columns([1, 2, 1])
    
    with center_col:
        st.title("LearnBot")
        st.subheader("Sign in to your learning dashboard")
        
        name_input = st.text_input("Full Name", placeholder="Enter your name")
        email_input = st.text_input("Google Email", placeholder="name@gmail.com")
        
        if st.button("Continue with Google", use_container_width=True, type="primary"):
            if name_input and "@" in email_input:
                st.session_state.username = name_input
                st.session_state.user_email = email_input
        
                st.session_state.chat_sessions = {} 
        
                saved_data = load_user_data(email_input)
        
                if saved_data:
                    st.session_state.chat_sessions = saved_data
                    st.session_state.current_chat = list(saved_data.keys())[0]
                else:
                    st.session_state.chat_sessions = {"Fresh Roadmap": {"messages": [], "tasks": []}}
                    st.session_state.current_chat = "Fresh Roadmap"
        
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Please provide a valid name and email.")
    st.stop()

#Sidebar
with st.sidebar:
    st.title("LearnBot")
    
    if st.button("New Chat", use_container_width=True, type="primary"):
        new_name = f"Roadmap {len(st.session_state.chat_sessions) + 1}"
        st.session_state.chat_sessions[new_name] = {"messages": [], "tasks": []}
        st.session_state.current_chat = new_name
        st.rerun()

    st.divider()
    st.caption("Recent History")
    
    for chat_name in list(st.session_state.chat_sessions.keys()):
        cols = st.columns([0.8, 0.2])
        if cols[0].button(chat_name, key=f"nav_{chat_name}", use_container_width=True):
            st.session_state.current_chat = chat_name
            st.rerun()
        if cols[1].button("←", key=f"edit_{chat_name}"):
            st.session_state.editing_name = chat_name

    if "editing_name" in st.session_state:
        st.divider()
        new_title = st.text_input("Rename session:", value=st.session_state.editing_name)
        if st.button("Save Name"):
            if new_title:
                st.session_state.chat_sessions[new_title] = st.session_state.chat_sessions.pop(st.session_state.editing_name)
                st.session_state.current_chat = new_title
                save_to_db(st.session_state.user_email, new_title, st.session_state.chat_sessions[new_title]["messages"], st.session_state.chat_sessions[new_title]["tasks"])
                del st.session_state.editing_name
                st.rerun()

    st.divider()
    if st.button("Sign Out", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

#Main section
st.header(f"Hi {st.session_state.username}")
st.caption(f"Current Session: {st.session_state.current_chat}")

tab_chat, tab_todo = st.tabs(["Chat", "Task Tracker"])

#Chat Tab
with tab_chat:
    active_chat = st.session_state.chat_sessions[st.session_state.current_chat]
    
    for msg in active_chat["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Tell LearnBot your current skill level and your end goal."):
        active_chat["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        try:
            res = requests.post(f"{BACKEND_URL}/chat", json={
                "message": prompt, 
                "history": active_chat["messages"][-10:]
            })
            bot_reply = res.json().get("content", "")
            
            new_tasks = re.findall(r"(?:Module|Chapter|Section)\s*\d+[:\-].+", bot_reply)
            for t in new_tasks:
                if t not in [item['task'] for item in active_chat["tasks"]]:
                    active_chat["tasks"].append({"task": t, "done": False})

            with st.chat_message("assistant"):
                st.markdown(bot_reply)
            active_chat["messages"].append({"role": "assistant", "content": bot_reply})
            
            save_to_db(st.session_state.user_email, st.session_state.current_chat, active_chat["messages"], active_chat["tasks"])
        except:
            st.error("Backend server is currently offline.")

with tab_todo:
    active_chat = st.session_state.chat_sessions[st.session_state.current_chat]
    active_tasks = active_chat["tasks"]
    
    if active_tasks:
        done_count = sum(1 for t in active_tasks if t["done"])
        total_tasks = len(active_tasks)
        progress = done_count / total_tasks
        st.progress(progress, text=f"{done_count} of {total_tasks} tasks completed")
        
        st.divider()
        
        for i, task_item in enumerate(active_tasks):
            t_col1, t_col2, t_col3 = st.columns([0.1, 0.8, 0.1])
            
            is_done = t_col1.checkbox(
                label=f"Mark {task_item['task']} as complete",
                value=task_item["done"],
                key=f"chk_{st.session_state.current_chat}_{i}",
                label_visibility="collapsed"
            )
            
            if is_done != task_item["done"]:
                active_tasks[i]["done"] = is_done
                save_to_db(st.session_state.user_email, st.session_state.current_chat, active_chat["messages"], active_tasks)
                st.rerun()

            t_col2.write(task_item["task"])
            
            if t_col3.button("Delete", key=f"del_{st.session_state.current_chat}_{i}"):
                active_tasks.pop(i)
                save_to_db(st.session_state.user_email, st.session_state.current_chat, active_chat["messages"], active_tasks)
                st.rerun()
    else:
        st.info("No tasks found. Generate a syllabus in the chat to begin.")

    st.divider()
    new_t = st.text_input("Add manual task or resource link", key="manual_input")
    if st.button("Add Task"):
        if new_t:
            active_tasks.append({"task": new_t, "done": False})
            save_to_db(st.session_state.user_email, st.session_state.current_chat, active_chat["messages"], active_tasks)
            st.rerun()