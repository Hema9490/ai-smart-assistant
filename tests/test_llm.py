import unittest
from unittest.mock import patch, Mock
from app.services.llm import generate_answer, _fallback_answer


class FallbackAnswerTests(unittest.TestCase):
    def test_no_context_gives_helpful_message(self):
        answer = _fallback_answer("What is X?", [])
        self.assertIn("don't have any documents", answer)

    def test_with_context_returns_relevant_snippet(self):
        chunks = [(1, "The capital of France is Paris.")]
        answer = _fallback_answer("What is the capital of France?", chunks)
        self.assertIn("Paris", answer)


class GenerateAnswerTests(unittest.TestCase):
    @patch("app.services.llm.settings")
    def test_no_api_key_uses_fallback(self, mock_settings):
        mock_settings.GROQ_API_KEY = ""
        answer, latency_ms, used_fallback = generate_answer(
            "test question", [(1, "some context")]
        )
        self.assertTrue(used_fallback)
        self.assertIsInstance(latency_ms, float)
        self.assertGreaterEqual(latency_ms, 0)

    @patch("app.services.llm.requests.post")
    @patch("app.services.llm.settings")
    def test_api_failure_falls_back_gracefully(self, mock_settings, mock_post):
        mock_settings.GROQ_API_KEY = "fake-key-for-test"
        mock_settings.GROQ_MODEL = "llama-3.1-8b-instant"
        mock_settings.GROQ_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"
        mock_post.side_effect = Exception("network error")

        answer, latency_ms, used_fallback = generate_answer(
            "test question", [(1, "some context")]
        )
        self.assertTrue(used_fallback)

    @patch("app.services.llm.requests.post")
    @patch("app.services.llm.settings")
    def test_successful_api_call_returns_llm_answer(self, mock_settings, mock_post):
        mock_settings.GROQ_API_KEY = "fake-key-for-test"
        mock_settings.GROQ_MODEL = "llama-3.1-8b-instant"
        mock_settings.GROQ_BASE_URL = "https://api.groq.com/openai/v1/chat/completions"

        mock_response = Mock()
        mock_response.raise_for_status = lambda: None
        mock_response.json.return_value = {
            "choices": [{"message": {"content": "This is the AI answer."}}]
        }
        mock_post.return_value = mock_response

        answer, latency_ms, used_fallback = generate_answer(
            "test question", [(1, "some context")]
        )
        self.assertFalse(used_fallback)
        self.assertEqual(answer, "This is the AI answer.")


if __name__ == "__main__":
    unittest.main()
