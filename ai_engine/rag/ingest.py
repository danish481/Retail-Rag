import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

# Load environment variables
load_dotenv()

RAW_DATA_DIR = "data/raw"
DB_PATH = "data/vector_store"

def build_vector_database():
    folders_to_ingest = ["B2B_Distributors", "B2C_Customers"]
    all_documents = []

    print("Step 1: Loading PDFs from raw data folders...")
    for folder in folders_to_ingest:
        folder_path = os.path.join(RAW_DATA_DIR, folder)
        if os.path.exists(folder_path):
            loader = PyPDFDirectoryLoader(folder_path)
            docs = loader.load()
            all_documents.extend(docs)
            print(f" -> Loaded {len(docs)} pages from {folder}")
        else:
            print(f" -> Warning: Folder {folder_path} not found.")

    if not all_documents:
        print("No documents found. Check your data/raw/ directory.")
        return

    print(f"\nStep 2: Splitting {len(all_documents)} pages into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(all_documents)
    print(f" -> Created {len(chunks)} text chunks.")

    print("\nStep 3: Initializing Local HuggingFace Embeddings...")
    # This downloads a lightweight, highly efficient open-source embedding model
    # It will run directly on your local hardware instead of making cloud API calls
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print(" -> Generating vectors and building FAISS index...")
    vector_db = FAISS.from_documents(chunks, embeddings)
    
    # Save the database locally
    os.makedirs(DB_PATH, exist_ok=True)
    vector_db.save_local(DB_PATH)
    
    print(f"\nSuccess! FAISS vector database saved to '{DB_PATH}'")

if __name__ == "__main__":
    build_vector_database()