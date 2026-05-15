import os
import re

try:
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
except Exception as import_error:
    FAISS = None
    HuggingFaceEmbeddings = None
    VECTOR_IMPORT_ERROR = import_error
else:
    VECTOR_IMPORT_ERROR = None

class EventKnowledgeRetriever:
    def __init__(self):
        index_path = os.path.join(os.path.dirname(__file__), "faiss_index")
        self.documents = self._load_text_documents()
        self.vectorstore = None

        if os.path.exists(index_path) and FAISS and HuggingFaceEmbeddings:
            try:
                self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
                self.vectorstore = FAISS.load_local(
                    index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
            except Exception as exc:
                print(f"Warning: FAISS index load failed, using lexical fallback: {exc}")
        elif VECTOR_IMPORT_ERROR:
            print(f"Warning: Vector dependencies unavailable, using lexical fallback: {VECTOR_IMPORT_ERROR}")
        elif not os.path.exists(index_path):
            print("Warning: FAISS index not found. Using text knowledge fallback.")

    def retrieve(self, query: str) -> str:
        if self.vectorstore:
            try:
                docs = self.vectorstore.similarity_search(query, k=3)
                return "\n\n".join([doc.page_content for doc in docs])
            except Exception as exc:
                print(f"Warning: Vector retrieval failed, using lexical fallback: {exc}")

        return self._lexical_search(query)

    def _load_text_documents(self) -> list[tuple[str, str]]:
        knowledge_dir = os.path.join(os.path.dirname(__file__), "knowledge")
        if not os.path.exists(knowledge_dir):
            return []

        chunks: list[tuple[str, str]] = []
        for file_name in sorted(os.listdir(knowledge_dir)):
            if not file_name.endswith(".txt"):
                continue

            path = os.path.join(knowledge_dir, file_name)
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()

            paragraphs = [part.strip() for part in re.split(r"\n\s*\n", content) if part.strip()]
            for paragraph in paragraphs:
                chunks.append((file_name, paragraph))
        return chunks

    def _lexical_search(self, query: str, k: int = 3) -> str:
        if not self.documents:
            return "Knowledge base not initialized."

        query_terms = set(self._tokens(query))
        scored = []
        for source, chunk in self.documents:
            chunk_terms = set(self._tokens(chunk))
            overlap = len(query_terms.intersection(chunk_terms)) * 2
            scored.append((overlap + self._intent_bonus(query, source, chunk), source, chunk))

        ranked = sorted(scored, key=lambda item: item[0], reverse=True)
        selected = ranked[:k] if ranked and ranked[0][0] > 0 else ranked[:1]

        return "\n\n".join([f"Source: {source}\n{chunk}" for _, source, chunk in selected])

    def _tokens(self, text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def _intent_bonus(self, query: str, source: str, chunk: str) -> int:
        query_lower = query.lower()
        chunk_lower = chunk.lower()
        source_lower = source.lower()
        bonus = 0

        for event_type in ["wedding", "corporate", "birthday", "anniversary"]:
            if event_type in query_lower and (event_type in source_lower or event_type in chunk_lower):
                bonus += 8

        intent_terms = {
            "timeline": ["timeline", "schedule", "run", "when"],
            "budget": ["budget", "cost", "allocation", "breakdown"],
            "vendor": ["vendor", "caterer", "photographer", "venue", "decor"],
            "advice": ["advice", "tip", "risk", "consideration"],
        }
        for intent, terms in intent_terms.items():
            if any(term in query_lower for term in terms) and intent in chunk_lower:
                bonus += 5

        return bonus

retriever = EventKnowledgeRetriever()
