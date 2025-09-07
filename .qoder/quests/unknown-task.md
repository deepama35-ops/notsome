# RAG Chat Evaluator Bot - Design Document

## Overview

The RAG Chat Evaluator Bot is a sophisticated conversational AI system designed to act as a personal assistant for career-related inquiries. The application combines Retrieval-Augmented Generation (RAG) capabilities with multi-model evaluation to provide accurate, contextual responses about a person's professional background while maintaining quality control through automated evaluation.

**Key Value Proposition:**
- Provides intelligent Q&A about professional background using RAG
- Ensures response quality through automated evaluation and retry mechanisms
- Captures user interest through email collection and automated recording
- Offers fallback data storage options for reliability

## Architecture

The system follows a modular, layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Gradio Web Interface]
    end
    
    subgraph "Controller Layer"
        CC[ChatbotController]
    end
    
    subgraph "Core Services"
        RAG[RAG Retriever]
        CHAT[Chat Service]
        EVAL[Evaluator Service]
        TOOLS[Tools Service]
    end
    
    subgraph "External APIs"
        OPENAI[OpenAI GPT-4]
        GEMINI[Google Gemini]
        SHEETS[Google Sheets]
    end
    
    subgraph "Data Storage"
        CHROMA[ChromaDB Vector Store]
        KB[Knowledge Base Files]
        CSV[CSV Fallback]
    end
    
    UI --> CC
    CC --> RAG
    CC --> CHAT
    CC --> EVAL
    CHAT --> TOOLS
    
    RAG --> CHROMA
    CHROMA --> KB
    CHAT --> OPENAI
    EVAL --> GEMINI
    TOOLS --> SHEETS
    TOOLS --> CSV
```

### Technology Stack

- **Web Framework**: Gradio (Python-based UI)
- **AI/ML**: LangChain, OpenAI GPT-4, Google Gemini
- **Vector Database**: ChromaDB with HuggingFace embeddings
- **Data Processing**: LangChain text splitters
- **External Integration**: Google Sheets API, gspread
- **Environment**: Python 3.x with extensive ML dependencies

## Component Architecture

### 1. Web Interface (`app.py`)

**Purpose**: Provides the user-facing chat interface using Gradio

**Key Features:**
- Conversational UI with message history
- State management for chat history and recorded emails
- Real-time message processing and response display

**State Management:**
- `history_state`: Maintains conversation context
- `processed_emails_state`: Tracks recorded user emails to prevent duplicates

### 2. ChatbotController (`controller.py`)

**Purpose**: Orchestrates the entire conversation flow and quality control

**Workflow:**
```mermaid
sequenceDiagram
    participant U as User
    participant C as Controller
    participant R as RAG Retriever
    participant CH as Chat Service
    participant E as Evaluator
    
    U->>C: Send message
    C->>R: Get relevant chunks
    R-->>C: Return context chunks
    C->>CH: Generate response with context
    CH-->>C: Return response + emails
    C->>E: Evaluate response quality
    E-->>C: Return evaluation
    
    alt Response not acceptable
        C->>CH: Retry with feedback
        CH-->>C: Return improved response
        C->>E: Re-evaluate
        E-->>C: Return evaluation
    end
    
    C-->>U: Return final response
```

**Quality Control Loop:**
- Implements retry mechanism for failed evaluations
- Provides feedback to chat service for response improvement
- Continues until acceptable response is generated

### 3. RAG Retriever (`rag.py`)

**Purpose**: Implements semantic search over knowledge base using vector embeddings

**Architecture:**
- **Document Processing**: Loads text files from knowledge base directory
- **Text Splitting**: Uses CharacterTextSplitter with 1000-character chunks and 300-character overlap
- **Embeddings**: HuggingFace sentence-transformers/all-MiniLM-L6-v2 model
- **Vector Storage**: ChromaDB for persistent vector storage
- **Retrieval**: Semantic search returning top 25 relevant chunks

**Database Management:**
- Automatic initialization on first run
- Persistent storage for subsequent runs
- Configurable chunk size and overlap parameters

### 4. Chat Service (`chat.py`)

**Purpose**: Handles conversation generation using OpenAI GPT-4 with function calling

**System Prompt Design:**
- Role-based prompt acting as specific person (Damla)
- Strict adherence to provided knowledge base
- Professional, engaging tone for potential clients/employers
- Email collection strategy integration

**Function Calling Integration:**
- `record_user_details` tool for capturing user information
- Email validation and duplicate prevention
- Contextual conversation steering toward contact collection

**Response Generation:**
- GPT-4-mini model with optimized parameters
- Context injection from RAG retrieval
- Tool call handling for email recording
- Retry mechanism with feedback incorporation

### 5. Evaluator Service (`evaluator.py`)

**Purpose**: Quality assurance using Google Gemini for response evaluation

**Evaluation Criteria:**
- Professional tone assessment
- Accuracy against knowledge base
- Appropriateness for target audience (clients/employers)
- Overall response quality

**Response Format:**
```python
class Evaluation(BaseModel):
    is_acceptable: bool
    feedback: str
```

**Integration:**
- Uses Gemini 2.0 Flash model
- Structured output parsing with Pydantic
- Detailed feedback for response improvement

### 6. Tools Service (`tools.py`)

**Purpose**: External integrations for data persistence and user management

**Google Sheets Integration:**
- Primary storage mechanism for user details
- Service account authentication via base64-encoded credentials
- Automatic spreadsheet management with timestamp tracking

**CSV Fallback System:**
- Automatic fallback when Google Sheets unavailable
- Local file storage with identical data structure
- Error handling and logging for troubleshooting

**Data Schema:**
- Timestamp, Email, Name, Notes columns
- UTF-8 encoding support
- Duplicate email prevention logic

## API Integration Layer

### OpenAI Integration

**Model**: GPT-4-mini-2024-07-18
**Configuration:**
- Max tokens: 400 (optimized for concise responses)
- Temperature: 0.5 (balanced creativity/consistency)
- Function calling enabled for tool integration

**Function Schema:**
```json
{
  "name": "record_user_details",
  "description": "Record user email and interest",
  "parameters": {
    "type": "object",
    "properties": {
      "email": {"type": "string"},
      "name": {"type": "string"},
      "notes": {"type": "string"}
    },
    "required": ["email"]
  }
}
```

### Google Gemini Integration

**Model**: Gemini 2.0 Flash
**Purpose**: Response quality evaluation
**Output**: Structured Pydantic models for consistent evaluation

### Google Sheets Integration

**Authentication**: Service account with OAuth2 credentials
**Scope**: Spreadsheets and Drive API access
**Operations**: Append-only data insertion with timestamp tracking

## Data Models & Storage

### Vector Database Schema

**ChromaDB Collections:**
- Document chunks with HuggingFace embeddings
- Metadata: source file, chunk index, character positions
- Retrieval configuration: k=25 for comprehensive context

### Knowledge Base Structure

**File Organization:**
- Text files in `knowledge_base/` directory
- UTF-8 encoding requirement
- Automatic loading and processing pipeline

### User Data Schema

**Google Sheets/CSV Format:**
```
| Timestamp           | Email              | Name    | Notes        |
|--------------------|--------------------|---------|--------------|
| 2024-01-01 12:00   | user@domain.com   | John    | Career query |
```

## Business Logic Layer

### Conversation Management

**Context Handling:**
- Multi-turn conversation support
- History injection for context awareness
- State persistence across user sessions

**Email Collection Strategy:**
- Natural conversation flow toward contact exchange
- Validation of email format compliance
- Duplicate prevention across sessions

### Quality Assurance Workflow

**Evaluation Loop:**
1. Generate initial response with RAG context
2. Evaluate response quality using Gemini
3. If unacceptable, provide specific feedback
4. Regenerate response with feedback integration
5. Re-evaluate until acceptable quality achieved

**Feedback Integration:**
- Previous response and rejection reason included in retry prompt
- Iterative improvement mechanism
- Quality threshold enforcement

### Error Handling & Resilience

**Graceful Degradation:**
- Google Sheets → CSV fallback for data persistence
- Missing knowledge base handling
- API failure recovery mechanisms

**Logging & Monitoring:**
- Tool call logging for debugging
- Evaluation failure tracking
- Database operation status monitoring

## Configuration Management

### Environment Variables

**Required Configuration:**
```env
OPENAI_API_KEY=<openai-key>
GOOGLE_API_KEY=<gemini-key>
GOOGLE_CREDENTIALS_JSON=<base64-encoded-service-account>
```

**Optional Parameters:**
- Model selection overrides
- Database persistence paths
- Chunk size and overlap configuration

### Security Considerations

**API Key Management:**
- Environment variable isolation
- No hardcoded credentials
- Secure credential loading patterns

**Data Privacy:**
- Local vector database storage
- Configurable data retention policies
- User consent implications for email collection

## Testing Strategy

### Unit Testing Framework

**Component Testing:**
- RAG retrieval accuracy validation
- Chat response generation testing
- Evaluation consistency checks
- Tool integration verification

**Mock Services:**
- External API response simulation
- Database operation mocking
- Error condition testing

### Integration Testing

**End-to-End Scenarios:**
- Complete conversation flow validation
- Quality assurance loop testing
- Data persistence verification
- Fallback mechanism validation

**Performance Testing:**
- Response time optimization
- Vector search efficiency
- Concurrent user handling
- Resource utilization monitoring