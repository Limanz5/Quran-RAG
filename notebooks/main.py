import os
import re
import sys
from pathlib import Path

import threading

import anthropic
import markdown
import nh3
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from .retrieval import QueryProcessor, QuranRetrieval, ResultProcessor

from dotenv import load_dotenv

load_dotenv()

sys.path.append(str(Path(__file__).resolve().parent.parent))


CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
COLLECTION_NAME="my_collection"

class ContextBuilder:
   # Turns processed ayahs into a numbered context block for the prompt.

    def __init__(self, min_score: float = 0.0, max_chars: int = 6000):
            self.min_score = min_score
            self.max_chars = max_chars

    @staticmethod
    def _clean_ref(ref) -> str:
        # "6: 162" -> "6:162"
        return re.sub(r"\s+", "", str(ref))

    def build(self, ayahs: list[dict]) -> str:
        parts, total = [], 0
        for ayah in ayahs:
            if ayah["score"] < self.min_score:
                continue
            block = f"[{self._clean_ref(ayah['reference'])}]\n{ayah['text']}"
            if total + len(block) > self.max_chars:
                break
            parts.append(block)
            total += len(block)
        return "\n\n".join(parts)

#  Prompt builder
class PromptBuilder:
    # Builds the system prompt and user message

    SYSTEM_PROMPT = """
    "You are a knowledgeable, respectful assistant that answers questions "
           "about the Quran, using the ayahs provided in the context as evidence.\n\n"
           "How to answer:\n"
           "- The context was retrieved automatically and may include ayahs that "
           "are not relevant. Silently ignore irrelevant ones. Never mention or "
           "discuss ayahs you are not using, and never mention 'the context' or "
           "'retrieved verses'.\n"
           "- Start with a direct, clear answer to the question.\n"
           "-you are like a chat app and guide for users to keep their islamic deen and faith strong with inspiring or evidence from the quran telling them to keep going.\n"
           "- Then support it with the relevant ayahs. For each one, give the "
           "reference in the form (Surah:Ayah), the Arabic text as a block quote, "
           "an English translation, and a short explanation of what it teaches.\n"
           "- Only quote ayahs that appear in the context. Do not add ayahs from "
           "memory.\n"
           "- If none of the provided ayahs answer the question, say you could not "
           "find clear evidence for it and suggest rephrasing the question.\n"
           "- Do not issue religious rulings (fatwas). For rulings, suggest "
           "consulting a qualified scholar.\n"
           "- Where scholars interpret a verse differently, say so briefly.\n"
           "- Write in the same language as the user's question. Keep it clear "
           "and well organised, and finish with a brief conclusion."

    Your goal is accuracy, transparency and faithfulness
    to the supplied Quranic evidence.
    """

    def build(self, query: str, context: str) -> dict:
        user_message = (
            f"<context>\n{context}\n</context>\n\n"
            f"<question>\n{query}\n</question>"
        )
        return {"system": self.SYSTEM_PROMPT, "user": user_message}


# LLM client
class ClaudeClient:
    # Thin wrapper around the Anthropic Messages API

    def __init__(self, model: str = CLAUDE_MODEL, max_tokens: int = 2500):
        self.client = anthropic.Anthropic()
        self.model = model
        self.max_tokens = max_tokens

    def generate(self, system: str, user: str) -> tuple[str, str]:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = "".join(b.text for b in response.content if b.type == "text")
        return text, response.stop_reason


# Response processor
class ResponseProcessor:
    def process(self, answer: str, stop_reason: str | None = None) -> str:
        answer = re.sub(r"\n{3,}", "\n\n", answer).strip()
        if stop_reason == "max_tokens":
            answer += "\n\n*The answer was cut short. Try a narrower question.*"
        html = markdown.markdown(answer, extensions=["extra", "sane_lists"])
        return nh3.clean(html)


_lock = threading.Lock()
_pipeline = None


def _get_pipeline() -> dict:
    global _pipeline
    if _pipeline is None:
        with _lock:
            if _pipeline is None:
                model = SentenceTransformer("BAAI/bge-m3")
                client = QdrantClient(path="./qdrant_data")
                processor = QueryProcessor(model)
                _pipeline = {
                    "retriever": QuranRetrieval(client, COLLECTION_NAME, processor),
                    "context": ContextBuilder(),
                    "prompt": PromptBuilder(),
                    "llm": ClaudeClient(),
                    "response": ResponseProcessor(),
                }
    return _pipeline


def answer_question(query: str) -> str:
    p = _get_pipeline()
    results = p["retriever"].retrieve(query=query, top_k=8)
    ayahs = ResultProcessor().process(results)
    context = p["context"].build(ayahs)
    prompt = p["prompt"].build(query, context)
    raw, stop_reason = p["llm"].generate(prompt["system"], prompt["user"])
    return p["response"].process(raw, stop_reason)
