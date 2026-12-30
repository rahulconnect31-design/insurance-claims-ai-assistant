"""Small insurance claims assistant.

I made this as a personal learning project. It reads a few sample
policy documents, searches for the part that matches a question,
and answers from that part only.

No real customer data is used here. The sample documents are
written by me for practice.
"""

import math
import re
import sqlite3
from collections import Counter
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "for",
    "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "should", "the", "to", "what", "when", "where", "which",
    "who", "with",
}


def clean_words(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOP_WORDS]


def split_into_chunks(text, chunk_size=3):
    """Split a document into small chunks of a few sentences."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    chunks = []
    for i in range(0, len(sentences), chunk_size):
        chunks.append(" ".join(sentences[i:i + chunk_size]))
    return chunks


class ClaimsAssistant:
    def __init__(self, docs_folder):
        self.chunks = []  # each item: {"source": file name, "text": chunk}
        folder = Path(docs_folder)
        for path in sorted(folder.glob("*.txt")):
            text = path.read_text(encoding="utf-8")
            for chunk in split_into_chunks(text):
                self.chunks.append({"source": path.name, "text": chunk})
        self._build_index()

    def _build_index(self):
        # Simple TF-IDF style scoring. Words that appear in many
        # chunks get less weight than rare, useful words.
        self.word_counts = [Counter(clean_words(c["text"])) for c in self.chunks]
        total = len(self.chunks)
        document_frequency = Counter()
        for counts in self.word_counts:
            for word in counts:
                document_frequency[word] += 1
        self.idf = {
            word: math.log((total + 1) / (count + 1)) + 1
            for word, count in document_frequency.items()
        }

    def search(self, question, top_k=2):
        question_words = clean_words(question)
        scored = []
        for index, counts in enumerate(self.word_counts):
            score = sum(counts[word] * self.idf.get(word, 0) for word in question_words)
            if score > 0:
                scored.append((score, index))
        scored.sort(reverse=True)
        return [(score, self.chunks[index]) for score, index in scored[:top_k]]

    def answer(self, question):
        results = self.search(question)
        if not results:
            return {
                "answer": "I do not know from these documents.",
                "source": None,
            }
        best = results[0][1]
        return {"answer": best["text"], "source": best["source"]}


def save_question(db_path, question, answer, source):
    """Keep a small log, like I would do with a SQL table at work."""
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS question_log "
        "(id INTEGER PRIMARY KEY, question TEXT, answer TEXT, source TEXT)"
    )
    conn.execute(
        "INSERT INTO question_log (question, answer, source) VALUES (?, ?, ?)",
        (question, answer, source),
    )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    import sys

    assistant = ClaimsAssistant(Path(__file__).parent / "sample_docs")
    question = " ".join(sys.argv[1:]) or "What documents are needed for a claim?"
    result = assistant.answer(question)
    print("Question:", question)
    print("Answer:", result["answer"])
    if result["source"]:
        print("Source:", result["source"])
    save_question(
        Path(__file__).parent / "question_log.db",
        question,
        result["answer"],
        result["source"],
    )
