import os
import time
from typing import List

from huggingface_hub import InferenceClient

from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain.embeddings.base import Embeddings
from dotenv import load_dotenv
load_dotenv()

class HFAPIEmbeddings(Embeddings):
    def __init__(
        self,
        model_name: str,
        api_token: str,
        batch_size: int = 8,
        sleep_seconds: float = 3.5,
    ):
        self.client = InferenceClient(
            provider="hf-inference",
            api_key=api_token,
        )
        self.model_name = model_name
        self.batch_size = batch_size
        self.sleep_seconds = sleep_seconds

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        embeddings = []
        
        batch_num = 0
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i : i + self.batch_size]

            batch_embeddings = self.client.feature_extraction(
                batch,
                model=self.model_name,
            )

            embeddings.extend(batch_embeddings)
            
            batch_num += 1
            total_processed = len(embeddings)
            print(f"batch {batch_num} done --> {total_processed} chunks")

            # ⏱ Rate-limit protection
            time.sleep(self.sleep_seconds)

        return embeddings

    def embed_query(self, text: str) -> List[float]:
        embedding = self.client.feature_extraction(
            [text],
            model=self.model_name,
        )[0]

        time.sleep(self.sleep_seconds)
        return embedding
    

def load_documents(docs_path="docs"):
    print(f"\n📂 Loading PDFs from: {docs_path}")

    if not os.path.exists(docs_path):
        raise FileNotFoundError(f"{docs_path} directory does not exist")

    loader = DirectoryLoader(
        path=docs_path,
        glob="*.pdf",
        loader_cls=PyPDFLoader,
    )

    documents = loader.load()

    if not documents:
        raise FileNotFoundError("No PDF files found")

    print(f"✅ Loaded {len(documents)} PDF pages")

    # Preview a few pages
    for i, doc in enumerate(documents[:3]):
        print(f"\n--- Page Preview {i+1} ---")
        print(f"Source: {doc.metadata['source']}")
        print(f"Page: {doc.metadata.get('page')}")
        print(f"Characters: {len(doc.page_content)}")
        print(doc.page_content[:150], "...")

    return documents


def split_documents(documents):
    print("\n✂️ Splitting documents into chunks...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    print(f"✅ Created {len(chunks)} chunks")

    for i, chunk in enumerate(chunks[:3]):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Source: {chunk.metadata['source']}")
        print(f"Page: {chunk.metadata.get('page')}")
        print(f"Length: {len(chunk.page_content)}")
        print(chunk.page_content[:150], "...")

    return chunks


def create_vector_store(chunks, persist_directory="db/chroma_db"):
    print("\n🧠 Creating embeddings and storing in ChromaDB...")

    embedding_model = HFAPIEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        # 🔁 Switch later to:
        # model_name="intfloat/e5-base-v2",
        api_token=os.environ["HF_TOKEN"],
        batch_size=8,
        sleep_seconds=3.5,
    )

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory,
        collection_metadata={"hnsw:space": "cosine"},
    )

    print(f"✅ Vector store saved at: {persist_directory}")
    return vectorstore


def run_ingestion_pipeline():  
    print("\n==============================")
    print("📚 PDF RAG INGESTION PIPELINE")
    print("==============================\n")

    docs_path = "docs"
    persist_directory = "db/chroma_db"

    if os.path.exists(persist_directory):
        print("⚠️ Vector store already exists. Loading...")

        embedding_model = HFAPIEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            api_token=os.environ["HF_TOKEN"],
            sleep_seconds=3.5,
        )

        vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=embedding_model,
            collection_metadata={"hnsw:space": "cosine"},
        )

        print(f"✅ Loaded {vectorstore._collection.count()} chunks")
        return vectorstore

    # Step 1: Load PDFs
    documents = load_documents(docs_path)

    # Step 2: Split into chunks
    chunks = split_documents(documents)

    # Step 3: Create vector store
    vectorstore = create_vector_store(chunks, persist_directory)

    print("\n🎉 Ingestion complete! PDFs are ready for RAG.")
    return vectorstore

if __name__ == "__main__":
    run_ingestion_pipeline()