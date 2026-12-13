# NEXUS AI

**Voice-Powered Enterprise Knowledge & Decision Agent**  
**Hackathon team:** CSK_STAR1

NEXUS AI is a prototype enterprise document assistant. Users can upload policy documents, ask questions by typing or speaking, and receive AI-generated answers with references to the retrieved documents.

> **Prototype notice:** The sample HR, IT, and travel policies are fictional demo materials. This project is not a production-ready enterprise security or compliance solution.

## Features

- Upload PDF, DOCX, and TXT files.
- Extract and split document text into searchable chunks.
- Retrieve relevant chunks using a **local keyword-overlap search**.
- Generate grounded answers with the Google Gemini API.
- Display source document names alongside answers.
- Record voice questions with Streamlit's native microphone input and transcribe them using SpeechRecognition.
- Generate spoken answers with gTTS, where configured.
- Display conversation history and a list of uploaded documents.

**Retrieval note:** The current MVP uses keyword matching, not vector embeddings or FAISS. Source labels identify retrieved documents; they are not verified page-level citations. Speech recognition and text-to-speech use external services and require network access.

## Technology stack

| Component | Technology |
| --- | --- |
| Frontend | Streamlit |
| API backend | FastAPI / Uvicorn |
| Language model | Google Gemini API (`google-genai`) |
| Retrieval | Local keyword-based chunk search |
| Document extraction | PyMuPDF, python-docx |
| Voice input | `st.audio_input`, SpeechRecognition |
| Voice output | gTTS |
| Local storage | `data/uploads/`, `vector_store/` |

## Project structure

```text
nexus-ai/
├── backend/
│   ├── __init__.py
│   ├── main.py          # /upload, /ask, /documents API endpoints
│   ├── upload.py        # Save and extract uploaded files
│   ├── rag.py           # Chunking and keyword retrieval
│   └── list_models.py   # Optional Gemini model diagnostic
├── frontend/
│   └── app.py           # Streamlit interface
├── data/
│   └── uploads/         # Created locally; ignored by Git
├── vector_store/        # Created locally; ignored by Git
├── .env                 # Local secrets; ignored by Git
├── .gitignore
├── requirements.txt
└── README.md
```

## Local setup (Windows PowerShell)

### 1. Clone and create an environment

```powershell
 git clone https://github.com/Mathin21/NEXUS-AI.git
 cd NEXUS-AI
 py -3.10 -m venv venv
 .\venv\Scripts\Activate.ps1
 python -m pip install -r requirements.txt
```

If `py -3.10` is unavailable, use a compatible installed Python version and `python -m venv venv`.

### 2. Configure your Gemini key

Create `.env` in the project root:

```dotenv
GEMINI_API_KEY=your_new_gemini_api_key
```

Use a newly generated key and **never commit `.env`**. The backend's configured Gemini text model must be available to your account. If a model returns `404 NOT_FOUND`, check available models and update the model name in `backend/main.py`.

### 3. Start FastAPI

In terminal 1, from the project root:

```powershell
python -m uvicorn backend.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 4. Start Streamlit

In terminal 2, with the virtual environment active:

```powershell
python -m streamlit run frontend/app.py
```

App: http://localhost:8501

Both processes must remain running during local use.

## How to use

1. Open the **Upload Documents** tab.
2. Upload one or more sample PDF, DOCX, or TXT policies.
3. Open **Ask Questions** and type a question, or record a voice question.
4. Review the generated answer and listed source document(s).
5. Play the generated voice response if available.

### Example demo questions

| Question | Expected sample-policy answer |
| --- | --- |
| How many annual leave days do employees receive? | 18 paid days |
| How many sick leave days are provided? | 12 days |
| What is the response time for a critical IT incident? | 15 minutes |
| What is the metro hotel reimbursement limit? | Rs 6,000 per night |
| When must travel expenses be submitted? | Within 10 working days |

Answers depend on the contents of the uploaded documents.

## API overview

- `POST /upload` - multipart form upload with field `file`.
- `POST /ask` - JSON request, e.g. `{"question": "How many annual leave days do employees receive?"}`.
- `GET /documents` - lists uploaded files, if the endpoint is enabled in `backend/main.py`.

## Architecture

1. Streamlit receives a document or a text/voice question.
2. FastAPI stores uploaded files and extracts text.
3. The retrieval module chunks text and saves local metadata.
4. A keyword search selects matching chunks.
5. Gemini generates an answer from the retrieved context.
6. Streamlit displays the answer and source filenames, with optional audio playback.

## Security and deployment limitations

- **Do not commit** API keys, `.env`, uploaded enterprise documents, local indices, or generated audio.
- Rotate any API key that has been exposed publicly or in shared messages.
- The local prototype does not implement authentication, authorization, tenant isolation, or production-grade file validation.
- Uploaded files and the local knowledge base are stored on disk; ephemeral cloud containers can lose them after restart. Add persistent storage and access controls before deployment.
- Re-uploading documents may create duplicate indexed chunks in the current MVP.
- Keyword retrieval may return incomplete or irrelevant evidence; validate answers before acting on them.

## Roadmap

- Permission-aware retrieval and document management.
- Persistent cloud document storage and searchable index.
- Embedding-based semantic retrieval with verified citations.
- More robust voice handling and deployment automation.

## Repository

[Mathin21/NEXUS-AI](https://github.com/Mathin21/NEXUS-AI)

---

Built as a hackathon demonstration of voice-enabled enterprise knowledge assistance.
