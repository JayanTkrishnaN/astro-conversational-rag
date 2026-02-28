# core/memory.py

from collections import defaultdict
from core.llm import LLMProvider


class SessionMemory:
    def __init__(self, window_size=5, max_messages=10):
        self.sessions = defaultdict(dict)
        self.window_size = window_size
        self.max_messages = max_messages

    def initialize_session(self, session_id, profile, zodiac):
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "profile": profile,
                "zodiac": zodiac,
                "messages": [],
                "summary": ""
            }

    def add_message(self, session_id, role, content):
        if session_id not in self.sessions:
            return  # safety guard

        self.sessions[session_id]["messages"].append({
            "role": role,
            "content": content
        })

        if len(self.sessions[session_id]["messages"]) > self.max_messages:
            self._summarize(session_id)

    def _summarize(self, session_id):
        messages = self.sessions[session_id]["messages"]
        existing_summary = self.sessions[session_id]["summary"]

        old_messages = messages[:-self.window_size]
        recent_messages = messages[-self.window_size:]

        text_to_summarize = "\n".join(
            [f"{m['role']}: {m['content']}" for m in old_messages]
        )

        summary_prompt = f"""
You are summarizing an astrology conversation.

Existing Summary:
{existing_summary}

New Conversation To Compress:
{text_to_summarize}

Create a concise updated summary preserving:
- Key advice
- Important reasoning
- Emotional tone
Keep it short.
"""

        try:
            summary = LLMProvider.generate(summary_prompt)
        except Exception:
            summary = existing_summary or "Conversation summarized."

        # Safety cap (avoid runaway summary size)
        summary = summary[:1500]

        self.sessions[session_id]["summary"] = summary
        self.sessions[session_id]["messages"] = recent_messages

    def get_context(self, session_id):
        if session_id not in self.sessions:
            return {
                "summary": "",
                "recent_messages": []
            }

        return {
            "summary": self.sessions[session_id]["summary"],
            "recent_messages": self.sessions[session_id]["messages"]
        }