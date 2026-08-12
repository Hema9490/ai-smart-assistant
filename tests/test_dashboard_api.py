import os
import tempfile
import unittest
from app import create_app


class DashboardApiTests(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app(db_path=self.db_path)
        self.client = self.app.test_client()

    def tearDown(self):
        os.remove(self.db_path)

    def test_stats_on_empty_db(self):
        res = self.client.get("/api/dashboard/stats")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["document_count"], 0)
        self.assertEqual(data["total_questions"], 0)
        self.assertEqual(data["avg_latency_ms"], 0)
        self.assertEqual(data["fallback_rate_pct"], 0)

    def test_stats_reflect_documents_and_chats(self):
        self.client.post("/api/documents", json={
            "title": "Doc 1", "content": "Some content about the product roadmap."
        })
        self.client.post("/api/chat", json={"session_id": "s1", "message": "What is the roadmap?"})

        res = self.client.get("/api/dashboard/stats")
        data = res.get_json()
        self.assertEqual(data["document_count"], 1)
        self.assertGreaterEqual(data["chunk_count"], 1)
        self.assertEqual(data["total_questions"], 1)
        self.assertEqual(data["fallback_rate_pct"], 100.0)  # no API key configured in this env

    def test_dashboard_page_renders(self):
        res = self.client.get("/dashboard")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Analytics Dashboard", res.data)

    def test_index_page_renders(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Knowledge Base", res.data)

    def test_health_check(self):
        res = self.client.get("/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
