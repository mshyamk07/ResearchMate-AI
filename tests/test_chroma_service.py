import unittest
from unittest.mock import patch

from backend.database.chroma_service import ChromaService


class ChromaServiceTests(unittest.TestCase):
    def test_get_paper_uses_pages_fallback_when_total_pages_missing(self):
        with patch.object(ChromaService, "collection") as mock_collection:
            mock_collection.get.return_value = {
                "metadatas": [
                    {
                        "title": "Example Paper",
                        "author": "Jane Doe",
                        "is_primary_chunk": True,
                        "pages": 7,
                    }
                ]
            }

            paper = ChromaService.get_paper("paper-1")

            self.assertEqual(paper["total_pages"], 7)
            self.assertEqual(paper["pages"], 7)


if __name__ == "__main__":
    unittest.main()
