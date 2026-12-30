import sqlite3
import tempfile
import unittest
from pathlib import Path

from claims_assistant import ClaimsAssistant, save_question, split_into_chunks


class TestClaimsAssistant(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        docs = Path(__file__).parent / "sample_docs"
        cls.assistant = ClaimsAssistant(docs)

    def test_documents_are_loaded(self):
        self.assertGreater(len(self.assistant.chunks), 3)

    def test_claim_documents_question(self):
        result = self.assistant.answer("What documents are needed for a vehicle claim?")
        self.assertEqual(result["source"], "claim_process.txt")
        self.assertIn("photos", result["answer"].lower())

    def test_not_covered_question(self):
        result = self.assistant.answer("Is normal wear and tear covered?")
        self.assertEqual(result["source"], "coverage_and_exclusions.txt")

    def test_report_time_question(self):
        result = self.assistant.answer("In how many days should I report an incident?")
        self.assertIn("30 days", result["answer"])

    def test_outside_question_says_do_not_know(self):
        result = self.assistant.answer("What is the capital of France?")
        self.assertEqual(result["answer"], "I do not know from these documents.")
        self.assertIsNone(result["source"])

    def test_split_into_chunks(self):
        chunks = split_into_chunks("One. Two. Three. Four.", chunk_size=2)
        self.assertEqual(len(chunks), 2)

    def test_save_question_to_sqlite(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "log.db"
            save_question(db, "Test question?", "Test answer.", "sample.txt")
            conn = sqlite3.connect(db)
            row = conn.execute("SELECT question, source FROM question_log").fetchone()
            conn.close()
            self.assertEqual(row, ("Test question?", "sample.txt"))


if __name__ == "__main__":
    unittest.main()
