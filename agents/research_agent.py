from rag.retriever import retriever


class ResearchAgent:
    """Retrieves planning knowledge from the local event knowledge base."""

    def research(self, event_type: str, city: str, preferences: str | None = None) -> str:
        query = f"How to plan a {event_type} event in {city}?"
        if preferences:
            query = f"{query} Preferences: {preferences}"
        return retriever.retrieve(query)

    def answer(self, query: str) -> str:
        return retriever.retrieve(query)
