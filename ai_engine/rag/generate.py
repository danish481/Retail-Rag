import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# Import the retriever engine we just built
from ai_engine.rag.retrieve import get_retriever

load_dotenv()

def get_rag_chain():
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError("ERROR: GOOGLE_API_KEY not found in .env")

    # 1. Initialize the LLM
    # We use gemini-2.5-flash because it is incredibly fast and cheap for text synthesis
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

    # 2. Setup the Local Retriever
    retriever = get_retriever()

    # 3. Create the Prompt Template
    # This instructs the LLM on exactly how to behave and where to look for answers
    system_prompt = (
        "You are an AI assistant for Tiara Matching Center, a fabric boutique in Navi Mumbai. "
        "Use the following pieces of retrieved context (which are invoice and bill extracts) to answer the question. "
        "If you don't know the answer or the context doesn't contain it, just say that you don't know. "
        "Do not hallucinate data. "
        "\n\nContext: {context}"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])

    # 4. Chain the LLM, Prompt, and Retriever together
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)

    return rag_chain

if __name__ == "__main__":
    print("=== Tiara Matching Center RAG System ===")
    print("Booting up the AI Engine...\n")
    
    rag_chain = get_rag_chain()
    print("System Online. Ask a question about the inventory or sales.")

    # A simple chat loop to test the system continuously
    while True:
        user_input = input("\nYour Question (or type 'exit'): ")
        if user_input.lower() == 'exit':
            break

        print("Thinking...")
        response = rag_chain.invoke({"input": user_input})
        
        print("\n--- Answer ---")
        print(response["answer"])