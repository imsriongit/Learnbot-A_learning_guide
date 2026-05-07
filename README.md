# LearnBot: AI-Driven RAG Learning Platform

LearnBot is a state-of-the-art **Retrieval-Augmented Generation (RAG)** application designed to help students generate structured learning roadmaps. By combining the power of **Google Gemini LLM** with real-time web search via **Tavily**, LearnBot provides accurate, up-to-date resources and task management.



## 🚀 Key Features
* **Intelligent RAG Pipeline:** Uses real-time web retrieval to ensure learning resources are current.
* **Stateful Persistence:** Tracks user progress and roadmaps using a containerized SQLite database.
* **Multi-User Support:** Secure login system with personalized task dashboards.
* **Cloud-Native Architecture:** Fully containerized with Docker and deployed on AWS EC2.

## 🛠️ Tech Stack
* **Frontend:** Streamlit (Python-based UI)
* **Backend:** FastAPI (High-performance async API)
* **LLM:** Google Gemini 1.5 Pro
* **Search Engine:** Tavily AI
* **Database:** SQLite (with Docker Volume persistence)
* **Infrastructure:** Docker, Docker Compose, AWS EC2

## 🏗️ Architecture
The system follows a microservices approach:
1.  **Frontend Container:** Handles user interactions and task visualization.
2.  **Backend Container:** Manages the RAG logic, API routing, and database operations.
3.  **Docker Network:** Facilitates secure communication between services.

🌐 Deployment
This project is live on AWS EC2.

Public URL: http://18.234.51.198:8501
