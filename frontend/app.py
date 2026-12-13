import streamlit as st
import requests
import speech_recognition as sr
from gtts import gTTS
import tempfile
import os

# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="NEXUS AI",
    page_icon="🤖",
    layout="wide"
)

# ==================================================
# SESSION STATE
# ==================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "question_input" not in st.session_state:
    st.session_state.question_input = ""

if "last_voice_text" not in st.session_state:
    st.session_state.last_voice_text = ""

# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.stButton>button {
    width: 100%;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# HEADER
# ==================================================

st.markdown("""
<div style='text-align:center;padding:20px;'>

<h1>🤖 NEXUS AI</h1>

<h3>
Voice-Powered Enterprise Knowledge & Decision Agent
</h3>

<p>
Enterprise document intelligence powered by
Gemini + Retrieval-Augmented Generation
</p>

</div>
""", unsafe_allow_html=True)

# ==================================================
# DOCUMENT COUNT
# ==================================================

try:

    response = requests.get(
        "http://localhost:8000/documents"
    )

    document_count = len(
        response.json()["documents"]
    )

except:

    document_count = 0

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Documents",
        document_count
    )

with col2:
    st.metric(
        "Model",
        "Gemini"
    )

with col3:
    st.metric(
        "Status",
        "Online"
    )

# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header("About")

    st.info("""
**Tech Stack**

- FastAPI
- Streamlit
- Gemini AI
- Enterprise RAG
""")

    st.success("Backend Connected")

    try:

        docs = requests.get(
            "http://localhost:8000/documents"
        ).json()

        st.subheader("📚 Documents")

        for doc in docs["documents"]:

            st.caption(
                f"📄 {doc}"
            )

    except:
        pass

# ==================================================
# TABS
# ==================================================

tab1, tab2 = st.tabs(
    [
        "📂 Upload Documents",
        "💬 Ask Questions"
    ]
)

# ==================================================
# UPLOAD TAB
# ==================================================

with tab1:

    st.subheader(
        "Upload Enterprise Documents"
    )

    uploaded_file = st.file_uploader(
        "Choose PDF, DOCX or TXT file",
        type=[
            "pdf",
            "docx",
            "txt"
        ]
    )

    if uploaded_file:

        if st.button(
            "Upload Document"
        ):

            try:

                with st.spinner(
                    "Uploading document..."
                ):

                    response = requests.post(
                        "http://localhost:8000/upload",
                        files={
                            "file":
                            (
                                uploaded_file.name,
                                uploaded_file,
                                uploaded_file.type
                            )
                        }
                    )

                if response.status_code == 200:

                    result = response.json()

                    st.success(
                        f"{uploaded_file.name} indexed successfully."
                    )

                    st.metric(
                        "Chunks Created",
                        result["chunks"]
                    )

                else:

                    st.error(
                        response.text
                    )

            except Exception as e:

                st.error(str(e))

# ==================================================
# QUESTION TAB
# ==================================================

with tab2:

    st.subheader("Ask Questions")

    # Clear Chat

    col1, col2 = st.columns([4, 1])

    with col2:

        if st.button("🗑️ Clear Chat"):

            st.session_state.history = []

            st.rerun()

    # Example Questions

    st.info("""
### Example Questions

• How many annual leave days do employees receive?

• How many sick leave days are provided?

• What is the response time for a critical incident?

• What is the hotel reimbursement limit in metro cities?

• By when should travel expenses be submitted?
""")

    # ==================================================
    # VOICE INPUT
    # ==================================================

    st.subheader("🎤 Voice Input")

    audio = st.audio_input(
        "Speak your question"
    )

    if audio is not None:

        try:

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".wav"
            ) as temp_audio:

                temp_audio.write(
                    audio.getvalue()
                )

                audio_path = temp_audio.name

            recognizer = sr.Recognizer()

            with sr.AudioFile(audio_path) as source:

                audio_data = recognizer.record(
                    source
                )

            recognized_text = recognizer.recognize_google(
                audio_data
            )

            st.success(
                f"Recognized: {recognized_text}"
            )

            if recognized_text != st.session_state.last_voice_text:

                st.session_state.last_voice_text = recognized_text

                st.session_state.question_input = recognized_text

                response = requests.post(
                    "http://localhost:8000/ask",
                    json={
                        "question": recognized_text
                    }
                )

                if response.status_code == 200:

                    result = response.json()

                    try:

                        tts = gTTS(
                            text=result["answer"],
                            lang="en"
                        )

                        tts.save(
                            "latest_response.mp3"
                        )

                    except:
                        pass

                    st.session_state.history.append(
                        {
                            "question": recognized_text,
                            "answer": result["answer"],
                            "sources": result["sources"]
                        }
                    )

                st.rerun()

        except Exception as e:

            st.error(
                f"Speech recognition failed: {e}"
            )

    # ==================================================
    # QUESTION INPUT
    # ==================================================

    question = st.text_input(
        "Ask a Question",
        key="question_input",
        placeholder="How many annual leave days do employees receive?"
    )

    if st.button("🔍 Ask NEXUS AI"):

        if not question:

            st.warning(
                "Please enter a question."
            )

        else:

            try:

                with st.spinner(
                    "Generating answer..."
                ):

                    response = requests.post(
                        "http://localhost:8000/ask",
                        json={
                            "question": question
                        }
                    )

                if response.status_code == 200:

                    result = response.json()

                    # Voice Output

                    try:

                        tts = gTTS(
                            text=result["answer"],
                            lang="en"
                        )

                        tts.save(
                            "latest_response.mp3"
                        )

                    except:
                        pass

                    st.session_state.history.append(
                        {
                            "question": question,
                            "answer": result["answer"],
                            "sources": result["sources"]
                        }
                    )

                    st.rerun()

                else:

                    st.error(
                        response.text
                    )

            except Exception as e:

                st.error(str(e))

    # ==================================================
    # CHAT HISTORY
    # ==================================================

    if not st.session_state.history:

        st.info("""
        👋 Welcome to NEXUS AI

        Upload enterprise documents and start asking questions.
        """)

    else:

        st.divider()

        st.subheader(
            "💬 Conversation"
        )

        for item in st.session_state.history:

            with st.chat_message("user"):

                st.write(
                    item["question"]
                )

            with st.chat_message("assistant"):

                st.write(
                    item["answer"]
                )

                if os.path.exists(
                    "latest_response.mp3"
                ):
                    st.audio(
                        "latest_response.mp3"
                    )

                for source in item["sources"]:

                    st.caption(
                        f"📄 {source}"
                    )

# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "NEXUS AI • Powered by Gemini • FastAPI • Streamlit • Enterprise RAG"
)