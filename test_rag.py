from rag.retriever import retriever

def test_rag():
    print("Testing RAG Retriever...")
    query = "What is the standard wedding timeline?"
    print(f"\nQuery: {query}")
    print("Response:")
    print("-" * 40)
    print(retriever.retrieve(query))
    print("-" * 40)

    query = "What are the budget considerations for a corporate event?"
    print(f"\nQuery: {query}")
    print("Response:")
    print("-" * 40)
    print(retriever.retrieve(query))
    print("-" * 40)

if __name__ == "__main__":
    test_rag()
