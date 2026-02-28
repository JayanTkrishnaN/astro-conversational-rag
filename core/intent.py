# core/intent.py

def classify_intent(message: str) -> str:
    msg = message.lower()

    intent_keywords = {
        "summary": ["summarize", "summary", "recap", "summarise"],
        "planet": ["planet", "venus", "mars", "saturn", "jupiter", "grah", "ग्रह"],
        "career": ["career", "job", "profession", "work", "promotion", "business", "करियर", "नौकरी"],
        "love": ["love", "relationship", "marriage", "partner", "romance", "relationship", "प्यार", "रिश्ता"],
        "stress": ["stress", "anxiety", "pressure", "tension", "mental", "तनाव"]
    }

    for intent, keywords in intent_keywords.items():
        if any(keyword in msg for keyword in keywords):
            return intent

    return "general"


RETRIEVAL_INTENTS = {"planet", "career", "love", "stress"}