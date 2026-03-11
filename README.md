# ChatbotForCse

AI-powered chatbot for Akdeniz University Computer Science Engineering (CSE) department students. The bot provides information about dining menus, department announcements, and answers general academic questions via WhatsApp.

## Documentation

Full documentation: https://cseakdeniz.mintlify.app/

## Architecture

The project consists of three main components:

- **Backend** (`backend/`) – Python FastAPI server handling chat requests, intent classification (Ollama + Fuzzy matching hybrid), and AI response generation (Google Gemini).
- **Data Pipeline** (`data-pipeline/`) – Python scheduler that scrapes CSE announcements and dining menu images, processes them with Gemini Vision API, and stores structured data in MongoDB.
- **WhatsApp Bot** (`whatsapp/`) – Node.js client using WPPConnect that bridges WhatsApp group messages to the backend API.

## Prerequisites

- Python 3.10+
- Node.js 18+
- MongoDB (or Docker)
- Google Gemini API key
- Ollama (optional, for local LLM classification)

## Quick Start

### 1. Environment Setup

Create a `.env` file in the project root:

```env
MONGO_CONNECTION_STRING=mongodb://localhost:27017
MONGO_DB_NAME=ChatBotCse
GEMINI_API_KEY=your_gemini_api_key
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2:7b
```

### 2. Start MongoDB

```bash
docker-compose up -d
```

### 3. Backend

```bash
cd backend
pip install -r backend_requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Data Pipeline

```bash
cd data-pipeline
pip install -r requirements.txt
python jobs/run_scheduler.py
```

### 5. WhatsApp Bot

```bash
cd whatsapp
npm install
npm start
```

## API Endpoints

| Method | Path                      | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | `/`                       | Welcome / status                   |
| GET    | `/health`                 | Health check                       |
| POST   | `/api/chat/`              | Send a chat message                |
| GET    | `/api/dining/{date}`      | Get dining menu for a date         |
| GET    | `/api/announcements/`     | Get latest announcements           |

## Authors

Emirhan Atar, Yahya Efe Kuruçay, Egemen Çamözü