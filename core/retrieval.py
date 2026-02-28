# core/retrieval.py

import json
import os
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document

# 🔹 Base directory (prevents path issues)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
VECTORSTORE_DIR = os.path.join(BASE_DIR, "vectorstore")

# 🔹 Initialize embeddings once
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def build_vectorstore():
    documents = []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    def safe_read_text(filename):
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            print(f"⚠️ Missing file: {filename}")
            return ""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def safe_read_json(filename):
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            print(f"⚠️ Missing file: {filename}")
            return {}
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    # Career Guidance
    text = safe_read_text("career_guidance.txt")
    for chunk in splitter.split_text(text):
        documents.append(
            Document(page_content=chunk, metadata={"source_type": "career"})
        )

    # Love Guidance
    text = safe_read_text("love_guidance.txt")
    for chunk in splitter.split_text(text):
        documents.append(
            Document(page_content=chunk, metadata={"source_type": "love"})
        )

    # Spiritual Guidance
    text = safe_read_text("spiritual_guidance.txt")
    for chunk in splitter.split_text(text):
        documents.append(
            Document(page_content=chunk, metadata={"source_type": "spiritual"})
        )

    # Zodiac Traits
    zodiac_data = safe_read_json("zodiac_traits.json")
    for sign, details in zodiac_data.items():
        content = f"""
Zodiac: {sign}
Personality: {details.get('personality', '')}
Strengths: {details.get('strengths', '')}
Challenges: {details.get('challenges', '')}
"""
        documents.append(
            Document(
                page_content=content,
                metadata={"source_type": "zodiac", "sign": sign}
            )
        )

    # Planetary Impacts
    planet_data = safe_read_json("planetary_impacts.json")
    for planet, description in planet_data.items():
        documents.append(
            Document(
                page_content=f"Planet: {planet}\nImpact: {description}",
                metadata={"source_type": "planet", "planet": planet}
            )
        )

    # Nakshatra Mapping
    nakshatra_data = safe_read_json("nakshatra_mapping.json")
    for nakshatra, info in nakshatra_data.items():
        documents.append(
            Document(
                page_content=f"Nakshatra: {nakshatra}\nDetails: {info}",
                metadata={"source_type": "nakshatra"}
            )
        )

    if not documents:
        raise ValueError("No documents loaded. Cannot build vectorstore.")

    vectorstore = FAISS.from_documents(documents, embeddings)

    os.makedirs(VECTORSTORE_DIR, exist_ok=True)
    vectorstore.save_local(VECTORSTORE_DIR)

    return vectorstore


def load_vectorstore():
    if not os.path.exists(VECTORSTORE_DIR):
        raise FileNotFoundError("Vectorstore directory not found.")

    return FAISS.load_local(
        VECTORSTORE_DIR,
        embeddings,
        allow_dangerous_deserialization=True
    )