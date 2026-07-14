import unittest

from backend.services.retrieval_service import RetrievalService


class RetrievalServiceTests(unittest.TestCase):
    def test_future_work_questions_boost_conclusion_text(self):
        metadata = {"page_number": 7, "chunk_number": 10}
        score = RetrievalService.score_candidate(
            "What future work is suggested?",
            "The authors recommend future research on multimodal fusion and explainable models.",
            metadata,
            70,
        )
        self.assertGreater(score, 70)

    def test_methodology_questions_boost_methods_text(self):
        metadata = {"page_number": 4, "chunk_number": 3}
        score = RetrievalService.score_candidate(
            "Explain methodology",
            "The methodology uses a supervised learning pipeline with an experimental framework.",
            metadata,
            68,
        )
        self.assertGreater(score, 68)

    def test_page_number_formatting_uses_unknown_fallback(self):
        self.assertEqual(RetrievalService.format_page_number(None), "Page Unknown")
        self.assertEqual(RetrievalService.format_page_number(""), "Page Unknown")


if __name__ == "__main__":
    unittest.main()
