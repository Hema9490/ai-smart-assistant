import unittest
from app.services.retrieval import chunk_text, search_chunks


class ChunkTextTests(unittest.TestCase):
    def test_short_text_returns_single_chunk(self):
        chunks = chunk_text("This is a short sentence.")
        self.assertEqual(len(chunks), 1)

    def test_long_text_splits_into_multiple_chunks(self):
        sentence = "This is a test sentence about artificial intelligence. "
        text = sentence * 40  # well over default chunk_size of 500
        chunks = chunk_text(text, chunk_size=200)
        self.assertGreater(len(chunks), 1)
        for c in chunks:
            self.assertLessEqual(len(c), 250)  # allow small overshoot for sentence boundaries

    def test_empty_text_returns_something_not_crash(self):
        chunks = chunk_text("   ")
        self.assertEqual(len(chunks), 1)


class SearchChunksTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [
            (1, "Python is a popular programming language for data science."),
            (2, "The Eiffel Tower is located in Paris, France."),
            (3, "Machine learning models require large amounts of training data."),
        ]

    def test_returns_relevant_chunk_first(self):
        results = search_chunks("What programming language is used for data science?", self.chunks)
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0][0], 1)

    def test_empty_chunk_list_returns_empty(self):
        self.assertEqual(search_chunks("anything", []), [])

    def test_top_k_limits_results(self):
        results = search_chunks("data", self.chunks, top_k=1)
        self.assertLessEqual(len(results), 1)

    def test_stopword_only_query_does_not_crash(self):
        results = search_chunks("the a is", self.chunks)
        self.assertGreaterEqual(len(results), 1)


if __name__ == "__main__":
    unittest.main()
