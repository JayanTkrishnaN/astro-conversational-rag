# core/conversation.py

from core.intent import classify_intent, RETRIEVAL_INTENTS
from core.memory import SessionMemory
from core.zodiac import get_zodiac_sign
from core.retrieval import load_vectorstore
from core.llm import LLMProvider


memory = SessionMemory()

# 🔹 Safe vectorstore loading
try:
    vectorstore = load_vectorstore()
except Exception as e:
    print(f"⚠️ Vectorstore failed to load: {e}")
    vectorstore = None


class ConversationEngine:

    def handle(self, request):

        session_id = request["session_id"]
        message = request["message"]
        profile = request["user_profile"]

        zodiac = get_zodiac_sign(profile["birth_date"])

        memory.initialize_session(session_id, profile, zodiac)
        memory.add_message(session_id, "user", message)

        intent = classify_intent(message)

        retrieved_docs = []
        retrieval_used = False

        # 🔹 Improved follow-up detection
        follow_up_keywords = ["why", "explain", "how so", "clarify"]

        is_follow_up = (
            len(memory.sessions[session_id]["messages"]) > 1
            and any(word in message.lower() for word in follow_up_keywords)
        )

        # 🔹 Intent-aware filtered retrieval (safe)
        if vectorstore and intent in RETRIEVAL_INTENTS and not is_follow_up:

            filter_map = {
                "career": {"source_type": "career"},
                "love": {"source_type": "love"},
                "stress": {"source_type": "spiritual"},
                "planet": {"source_type": "planet"}
            }

            if intent in filter_map:
                try:
                    retrieved_docs = vectorstore.similarity_search(
                        message,
                        k=3,
                        filter=filter_map[intent]
                    )
                    retrieval_used = True
                except Exception as e:
                    print(f"⚠️ Retrieval error: {e}")
                    retrieved_docs = []
                    retrieval_used = False

        # 🔹 Always inject zodiac-specific traits
        if vectorstore:
            try:
                zodiac_docs = vectorstore.similarity_search(
                    zodiac,
                    k=1,
                    filter={"source_type": "zodiac"}
                )
                retrieved_docs.extend(zodiac_docs)
            except Exception as e:
                print(f"⚠️ Zodiac retrieval error: {e}")

        # 🔹 Collect context sources
        context_sources = list(
            set(doc.metadata.get("source_type") for doc in retrieved_docs)
        )

        context = memory.get_context(session_id)

        # 🔹 Build retrieved knowledge text
        retrieved_text = "\n\n".join(
            [doc.page_content for doc in retrieved_docs]
        )

        # 🔹 Build recent conversation text
        recent_messages_text = "\n".join(
            [f"{m['role']}: {m['content']}" for m in context["recent_messages"]]
        )

        # 🔹 Hindi toggle
        language_instruction = ""
        if profile.get("preferred_language") == "hi":
            language_instruction = "All output must be strictly in Hindi."

        # 🔹 Final Prompt
        prompt = f"""
You are a wise and emotionally intelligent Vedic astrologer.

User Profile:
Name: {profile['name']}
Zodiac: {zodiac}

Conversation Summary:
{context['summary']}

Recent Conversation:
{recent_messages_text}

Retrieved Knowledge:
{retrieved_text}

User Question:
{message}

Instructions:
- Base reasoning primarily on retrieved knowledge.
- If knowledge is insufficient, respond cautiously.
- Do NOT fabricate planetary events.
- Do NOT give deterministic predictions.
- Personalize using zodiac traits.
- Keep tone calm and supportive.
{language_instruction}
"""

        # 🔹 Call LLM (safe via retry logic inside provider)
        response_text = LLMProvider.generate(prompt)

        # 🔎 Improved grounding check
        if retrieval_used and retrieved_docs:
            grounded = any(
                any(word.lower() in response_text.lower()
                    for word in doc.page_content.split()[:5])
                for doc in retrieved_docs
            )

            if not grounded:
                print("⚠️ Weak grounding signal detected.")

        # 🔹 Store assistant reply in memory
        memory.add_message(session_id, "assistant", response_text)

        return {
            "response": response_text.strip(),
            "zodiac": zodiac,
            "context_used": context_sources,
            "retrieval_used": retrieval_used
        }