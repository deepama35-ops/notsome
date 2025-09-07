# RAG Chat Evaluator Bot

A sophisticated chatbot API that uses LangChain RAG for chunk retrieval, OpenAI for generation, and Gemini for response evaluation. Now with a modern Next.js frontend!

## 🔧 Features

- 📚 Retrieval-Augmented Generation (RAG) with LangChain + ChromaDB
- 🤖 Chat API powered by OpenAI's GPT-4o-mini
- ✅ Gemini-based evaluator checks tone + accuracy
- 🛠️ Records user emails to Google Sheets or CSV fallback
- 🌐 Modern Next.js frontend with professional UI
- 🚀 FastAPI backend with CORS support

## 🏗️ Architecture

```
├── backend/          # FastAPI backend server
│   ├── app.py       # Main API server
│   ├── controller.py # Chat orchestration
│   ├── chat.py      # OpenAI integration
│   ├── rag.py       # RAG retrieval system
│   ├── evaluator.py # Gemini evaluation
│   └── tools.py     # Email recording
└── frontend/         # Next.js frontend
    ├── app/         # Next.js app directory
    ├── components/  # React components
    └── lib/         # Utilities
```

## 🚀 Setup

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file with required keys:
```env
GOOGLE_API_KEY=<your-google-api-key>
OPENAI_API_KEY=<your-openai-api-key>
GOOGLE_CREDENTIALS_JSON=<base64-encoded-service-account-json>
```

5. Populate the knowledge base:
   - Edit `knowledge_base/summary.txt` with Damla's actual background information
   - This is crucial for the RAG system to work properly

6. Start the backend server:
```bash
python app.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
pnpm install
```

3. Create `.env.local` file:
```env
BACKEND_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## 📚 API Endpoints

- `GET /` - API status
- `GET /health` - Health check
- `POST /api/chat` - Chat endpoint

### Chat Request Format:
```json
{
  "message": "Tell me about Damla's experience",
  "history": [
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hi! How can I help you?"}
  ],
  "recorded_emails": []
}
```

### Chat Response Format:
```json
{
  "reply": "Damla has extensive experience in...",
  "recorded_emails": ["user@example.com"]
}
```

## 🔧 Configuration

### Required Environment Variables

**Backend (.env):**
- `OPENAI_API_KEY` - Your OpenAI API key
- `GOOGLE_API_KEY` - Your Google API key for Gemini
- `GOOGLE_CREDENTIALS_JSON` - Base64 encoded Google service account JSON

**Frontend (.env.local):**
- `BACKEND_URL` - Backend API URL (default: http://localhost:8000)

## 🚀 Production Deployment

1. **Backend**: Deploy the FastAPI app to your preferred hosting service
2. **Frontend**: Build and deploy the Next.js app
3. **Update CORS**: Modify `allow_origins` in `backend/app.py` to include your frontend domain
4. **Environment**: Set production environment variables

## 📝 Notes

- The knowledge base (`knowledge_base/summary.txt`) must be populated with actual content for the RAG system to work
- The system includes quality control with automatic retry on failed evaluations
- Email collection works with both Google Sheets and CSV fallback
- The frontend provides a professional, responsive interface optimized for business use


