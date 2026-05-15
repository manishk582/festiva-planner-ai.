import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

def build_knowledge_base():
    """Ingests documents from the knowledge directory and builds a FAISS index."""
    knowledge_dir = os.path.join(os.path.dirname(__file__), "knowledge")
    index_path = os.path.join(os.path.dirname(__file__), "faiss_index")
    
    print(f"Loading documents from {knowledge_dir}...")
    loader = DirectoryLoader(knowledge_dir, glob="*.txt", loader_cls=TextLoader)
    documents = loader.load()
    
    print(f"Loaded {len(documents)} documents.")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = text_splitter.split_documents(documents)
    
    print(f"Split into {len(texts)} chunks.")
    
    print("Initializing HuggingFace embeddings (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("Building FAISS index...")
    vectorstore = FAISS.from_documents(texts, embeddings)
    
    print(f"Saving FAISS index to {index_path}...")
    vectorstore.save_local(index_path)
    
    print("Knowledge base built successfully!")

if __name__ == "__main__":
    build_knowledge_base()
