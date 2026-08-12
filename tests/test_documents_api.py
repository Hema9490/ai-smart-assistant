import os
import tempfile
import unittest
from app import create_app


class DocumentsApiTests(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app(db_path=self.db_path)
        self.client = self.app.test_client()

    def tearDown(self):
        os.remove(self.db_path)

    def test_list_documents_empty_initially(self):
        res = self.client.get("/api/documents")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), [])

    def test_create_document_success(self):
        res = self.client.post("/api/documents", json={
            "title": "Company Policy",
            "content": "Employees get 20 days of paid leave per year. Remote work is allowed twice a week.",
        })
        self.assertEqual(res.status_code, 201)
        data = res.get_json()
        self.assertEqual(data["title"], "Company Policy")
        self.assertGreaterEqual(data["chunk_count"], 1)

    def test_create_document_missing_title_fails(self):
        res = self.client.post("/api/documents", json={"content": "some content"})
        self.assertEqual(res.status_code, 400)

    def test_create_document_missing_content_fails(self):
        res = self.client.post("/api/documents", json={"title": "Title only"})
        self.assertEqual(res.status_code, 400)

    def test_delete_document(self):
        create_res = self.client.post("/api/documents", json={
            "title": "Temp Doc", "content": "This will be deleted."
        })
        doc_id = create_res.get_json()["id"]

        del_res = self.client.delete(f"/api/documents/{doc_id}")
        self.assertEqual(del_res.status_code, 200)

        list_res = self.client.get("/api/documents")
        self.assertEqual(list_res.get_json(), [])

    def test_delete_nonexistent_document_returns_404(self):
        res = self.client.delete("/api/documents/9999")
        self.assertEqual(res.status_code, 404)

    def test_delete_cascades_to_chunks(self):
        create_res = self.client.post("/api/documents", json={
            "title": "Doc", "content": "Sentence one. Sentence two. Sentence three."
        })
        doc_id = create_res.get_json()["id"]
        self.client.delete(f"/api/documents/{doc_id}")

        # If cascade failed, chat search over orphaned chunks would still find them.
        chat_res = self.client.post("/api/chat", json={
            "session_id": "s1", "message": "Sentence one"
        })
        self.assertEqual(chat_res.get_json()["sources"], [])


if __name__ == "__main__":
    unittest.main()
