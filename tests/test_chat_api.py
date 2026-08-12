import os
import tempfile
import unittest
from app import create_app


class ChatApiTests(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app(db_path=self.db_path)
        self.client = self.app.test_client()
        self.client.post("/api/documents", json={
            "title": "Leave Policy",
            "content": "Employees get 20 days of paid leave per year. Sick leave is unlimited with a doctor's note.",
        })

    def tearDown(self):
        os.remove(self.db_path)

    def test_chat_without_session_id_fails(self):
        res = self.client.post("/api/chat", json={"message": "How many leave days?"})
        self.assertEqual(res.status_code, 400)

    def test_chat_without_message_fails(self):
        res = self.client.post("/api/chat", json={"session_id": "s1"})
        self.assertEqual(res.status_code, 400)

    def test_chat_returns_answer_in_fallback_mode(self):
        # No GROQ_API_KEY is set in this environment, so this exercises fallback mode.
        res = self.client.post("/api/chat", json={
            "session_id": "s1", "message": "How many paid leave days do employees get?"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn("answer", data)
        self.assertTrue(data["used_fallback"])
        self.assertIn("20 days", data["answer"])

    def test_chat_with_no_documents_gives_helpful_message(self):
        fd, empty_db = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        app = create_app(db_path=empty_db)
        client = app.test_client()
        res = client.post("/api/chat", json={"session_id": "s1", "message": "anything?"})
        data = res.get_json()
        self.assertIn("don't have any documents", data["answer"])
        os.remove(empty_db)

    def test_chat_history_persists(self):
        self.client.post("/api/chat", json={"session_id": "s1", "message": "Question one?"})
        self.client.post("/api/chat", json={"session_id": "s1", "message": "Question two?"})

        res = self.client.get("/api/chat/history/s1")
        self.assertEqual(res.status_code, 200)
        history = res.get_json()
        # 2 user + 2 assistant messages
        self.assertEqual(len(history), 4)
        self.assertEqual(history[0]["role"], "user")

    def test_different_sessions_have_isolated_history(self):
        self.client.post("/api/chat", json={"session_id": "s1", "message": "Q from s1"})
        self.client.post("/api/chat", json={"session_id": "s2", "message": "Q from s2"})

        s1_history = self.client.get("/api/chat/history/s1").get_json()
        s2_history = self.client.get("/api/chat/history/s2").get_json()
        self.assertEqual(len(s1_history), 2)
        self.assertEqual(len(s2_history), 2)


if __name__ == "__main__":
    unittest.main()
