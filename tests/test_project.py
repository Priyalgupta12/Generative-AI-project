import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import generate_construction_content, load_env_file
from database import get_report, init_db, list_reports, save_report
from llm_client import generate_text
from vector_store import SimpleVectorDB


class ProjectTests(unittest.TestCase):
    def test_vector_search_ranks_relevant_document(self):
        documents = [
            {"title": "Safety", "content": "PPE toolbox talk site hazards"},
            {"title": "Quality", "content": "Concrete testing and workmanship"},
        ]

        results = SimpleVectorDB(documents).search("PPE site safety", top_k=1)

        self.assertEqual(results[0]["document"]["title"], "Safety")
        self.assertGreater(results[0]["score"], 0)

    def test_report_history_round_trip(self):
        user_input = {
            "project_name": "Northside Centre",
            "document_type": "Daily Progress Report",
            "topic": "Concrete pour completed",
            "tone": "Professional",
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "reports.sqlite3"
            init_db(db_path)
            report_id = save_report(user_input, "Sample draft", "Demo", db_path)

            report = get_report(report_id, db_path)
            recent = list_reports(db_path=db_path)

        self.assertEqual(report["content"], "Sample draft")
        self.assertEqual(report["project_name"], "Northside Centre")
        self.assertEqual(recent[0]["id"], report_id)

    def test_generation_works_without_api_key(self):
        user_input = {
            "project_name": "Northside Centre",
            "document_type": "Site Report",
            "topic": "Concrete slab progress",
            "tone": "Professional",
        }

        with patch.dict(os.environ, {}, clear=True):
            report, sources = generate_construction_content(user_input)

        self.assertIn("demo mode", report.lower())
        self.assertTrue(sources)

    def test_env_file_reads_quoted_values(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            env_file = Path(temp_dir) / ".env"
            env_file.write_text('SITESCRIBE_TEST_VALUE="ready"\n', encoding="utf-8")
            with patch.dict(os.environ, {}, clear=True):
                load_env_file(env_file)
                self.assertEqual(os.environ["SITESCRIBE_TEST_VALUE"], "ready")

    def test_fallback_is_available_without_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            result = generate_text([{"role": "user", "content": "Topic: site progress"}])

        self.assertIn("demo mode", result.lower())


if __name__ == "__main__":
    unittest.main()
