from fastapi import FastAPI
from fastapi import File
from fastapi import UploadFile

from backend.upload import save_file, extract_text
from backend.rag import add_document, search

from google import genai
from dotenv import load_dotenv
import os

from pydantic import BaseModel

class QuestionRequest(BaseModel):
    question: str
load_dotenv()

app = FastAPI()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):

    file_path = await save_file(file)

    text = extract_text(
        file_path
    )

    chunks = add_document(
        text,
        file.filename
    )

    return {
        "status": "success",
        "chunks": chunks
    }


@app.get("/documents")
def get_documents():

    files = os.listdir(
        "data/uploads"
    )

    return {
        "documents": files
    }


@app.post("/ask")
async def ask_question(
    payload: QuestionRequest
):

    question = payload.question

    contexts = search(question)

    context_text = "\n\n".join(
        [
            c["text"]
            for c in contexts
        ]
    )

    prompt = f"""
        You are NEXUS AI.

        Rules:
        1. Answer only from the provided context.
        2. Be concise.
        3. If information is missing, say so.
        4. Mention the source document.

        Context:
        {context_text}

        Question:
        {question}
        """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return {
        "answer":
        response.text,

        "sources":
        list(
            set(
                [
                    c["source"]
                    for c in contexts
                ]
            )
        )
    }