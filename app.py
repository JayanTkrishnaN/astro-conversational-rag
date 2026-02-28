# app.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
from core.conversation import ConversationEngine


app = FastAPI(title="Astro Conversational Insight Agent")

engine = ConversationEngine()


# 🔹 User Profile Schema
class UserProfile(BaseModel):
    name: str
    birth_date: str
    birth_time: str
    birth_place: str
    preferred_language: Optional[str] = "en"

    # Validate birth_date format
    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, v):
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("birth_date must be in YYYY-MM-DD format")
        return v


# 🔹 Chat Request Schema
class ChatRequest(BaseModel):
    session_id: str
    message: str
    user_profile: UserProfile


@app.post("/chat")
def chat(request: ChatRequest):
    try:
        # Prevent empty messages
        if not request.message.strip():
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        return engine.handle(request.model_dump())

    except HTTPException:
        raise

    except Exception as e:
        print(f"API error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error. Please try again."
        )