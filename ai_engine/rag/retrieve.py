import os
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DB_PATH = "data/vector_store"

def get_retriever():
    print("Loading embedding model...")
    # We MUST use the exact same embedding model we used to build the database
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"FAISS database not found at {DB_PATH}. Please run ingest.py first.")
        
    print("Loading local FAISS index...")
    # 'allow_dangerous_deserialization=True' is required by LangChain to load local .pkl files. 
    # It is perfectly safe here since we created the files ourselves.
    vector_db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
    
    # Convert the vector store into a retriever engine
    # k=5 means it will return the top 5 most relevant document chunks
    return vector_db.as_retriever(search_kwargs={"k": 5})

if __name__ == "__main__":
    print("=== RAG Retrieval Engine Test ===")
    retriever = get_retriever()
    
    # The ultimate test: Can it find specific seasonal data?
    test_query = "Show me invoices containing Zari Work Material"
    
    print(f"\nExecuting Vector Search for: '{test_query}'")
    print("-" * 50)
    
    results = retriever.invoke(test_query)
    
    if not results:
        print("No results found.")
    else:
        for i, doc in enumerate(results):
            print(f"--- Top Result {i+1} ---")
            print(f"Source File: {doc.metadata.get('source', 'Unknown')}")
            # Print the first 250 characters of the chunk so we can verify it found the right table rows
            print(f"Content Snippet:\n{doc.page_content[:250].strip()}...\n")