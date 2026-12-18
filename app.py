import streamlit as st
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from io import BytesIO
import hashlib
from langchain_groq import ChatGroq

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="PDF Chatbot",
    page_icon="📚",
    layout="wide"
)

st.title("📚 PDF Chatbot using LLM")
st.write("Upload your PDF and ask questions based on its content.")

# ---------------- GROQ API ----------------
api_key = st.secrets["GROQ_API_KEY"]

# ---------------- LOAD EMBEDDING MODEL ----------------
@st.cache_resource
def load_embedding_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

embedding_model = load_embedding_model()

# ---------------- PDF PROCESSING ----------------
def process_pdf(pdf_bytes):

    pdf = PdfReader(BytesIO(pdf_bytes))

    text = ""

    for page in pdf.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    if not text.strip():
        return [], None

    # Split text into chunks
    chunk_size = 500
    overlap = 50

    chunks = []

    start = 0

    while start < len(text):
        chunk = text[start:start + chunk_size]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    # Create embeddings
    embeddings = embedding_model.encode(chunks)

    embeddings = np.array(embeddings).astype("float32")

    # Create FAISS index
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    return chunks, index


# ---------------- PDF UPLOAD ----------------
st.subheader("📄 Upload Your PDF")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)

if uploaded_file:

    pdf_bytes = uploaded_file.getvalue()

    pdf_hash = hashlib.sha256(pdf_bytes).hexdigest()

    if st.session_state.get("pdf_hash") != pdf_hash:

        with st.spinner("Reading PDF and creating search index..."):

            chunks, index = process_pdf(pdf_bytes)

            st.session_state["pdf_hash"] = pdf_hash
            st.session_state["chunks"] = chunks
            st.session_state["index"] = index

    chunks = st.session_state["chunks"]
    index = st.session_state["index"]

    if index is None:
        st.error("No readable text found in this PDF.")
    else:
        st.success("PDF uploaded and processed successfully!")

        st.write("Total text chunks:", len(chunks))

        # ---------------- ASK QUESTION ----------------
        st.subheader("💬 Ask Questions")

        question = st.text_input(
            "Enter your question about the PDF:"
        )

        if st.button("Get Answer"):

            if question.strip():

                with st.spinner("Searching PDF and generating answer..."):

                    # Convert question into embedding
                    question_embedding = embedding_model.encode(
                        [question]
                    )

                    question_embedding = np.array(
                        question_embedding
                    ).astype("float32")

                    # Search relevant chunks
                    distances, indices = index.search(
                        question_embedding, 4
                    )

                    context = "\n\n".join(
                        chunks[i]
                        for i in indices[0]
                        if i < len(chunks)
                    )

                    # Connect to Groq AI
                    llm = ChatGroq(
                        model="openai/gpt-oss-120b",
                        temperature=0.2,
                        api_key=api_key
                    )

                    prompt = f"""
                    You are a helpful PDF question-answering assistant.

                    Answer the question using ONLY the context below.

                    If the answer is not available in the context,
                    say: "The answer is not available in the uploaded PDF."

                    Context:
                    {context}

                    Question:
                    {question}

                    Answer:
                    """

                    response = llm.invoke(prompt)

                st.subheader("🤖 Answer")
                st.write(response.content)

            else:
                st.warning("Please enter a question.")

else:
    st.info("Please upload a PDF to get started.")
