from backend.services.llm_service import LLMService

answer = LLMService.generate_answer(
    "What is AI?",
    "Artificial Intelligence is the simulation of human intelligence by machines."
)

print(answer)