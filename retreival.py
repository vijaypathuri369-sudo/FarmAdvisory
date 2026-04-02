from ingestion_pipeline import HFAPIEmbeddings
from langchain_chroma import Chroma
import os
from dotenv import load_dotenv

load_dotenv()

persistent_directory = "db/chroma_db"

embedding_model = HFAPIEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    api_token=os.environ["HF_TOKEN"],
    sleep_seconds=3.5,
)

db = Chroma(
    persist_directory=persistent_directory,
    embedding_function=embedding_model,
    collection_metadata={"hnsw:space": "cosine"}  
)

# query = "How can AEZ support crop planning under climate variability?"

retriever = db.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 4,           # Final number of docs
        "fetch_k": 10,    # Initial pool to select from
        "lambda_mult": 0.5  # 0=max diversity, 1=max relevance
    }
)

# docs = retriever.invoke(query)
# print(f"Retrieved {len(docs)} documents (λ=0.5):\n")

# print("user query:", query + "\n")
# for i, doc in enumerate(docs, 1):
#     print(f"Document {i}:"+"\n")
#     print("Metadata:", doc.metadata )
#     print(f"{doc.page_content}\n")


def retrieve_docs(question):
    docs = retriever.invoke(question)
    print(f"Retrieved {len(docs)} documents :\n")
    return docs