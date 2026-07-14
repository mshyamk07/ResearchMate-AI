import unittest

from backend.services.conversation_memory import ConversationMemoryService


class ConversationMemoryServiceTests(unittest.TestCase):
    def test_memory_persists_turns_for_session(self):
        ConversationMemoryService.clear_session("session-1")
        ConversationMemoryService.add_turn(
            "session-1",
            "What is cognitive load?",
            "Cognitive load is the mental effort required to process information.",
            paper_id="paper-1",
        )

        history = ConversationMemoryService.get_history("session-1")
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["user"], "What is cognitive load?")


if __name__ == "__main__":
    unittest.main()
