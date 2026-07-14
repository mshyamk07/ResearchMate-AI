class ConversationMemoryService:
    _memory = {}

    @classmethod
    def add_turn(cls, session_id, user_query, assistant_answer, paper_id=None, topic=None):
        if not session_id:
            return

        session_memory = cls._memory.setdefault(session_id, [])
        session_memory.append({
            "user": user_query,
            "assistant": assistant_answer,
            "paper_id": paper_id,
            "topic": topic,
        })

    @classmethod
    def get_history(cls, session_id):
        return list(cls._memory.get(session_id, []))

    @classmethod
    def clear_session(cls, session_id):
        cls._memory.pop(session_id, None)

    @classmethod
    def get_context(cls, session_id):
        history = cls.get_history(session_id)
        if not history:
            return ""

        recent = history[-3:]
        context_lines = []
        for turn in recent:
            context_lines.append(f"User: {turn['user']}")
            context_lines.append(f"Assistant: {turn['assistant']}")
        return "\n".join(context_lines)
