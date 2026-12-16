# backend/evals/seed.py
import os
from dotenv import load_dotenv
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

def seed_evaluation_db():
    print("🌱 Starting Evaluation Database Seeding...")
    
    # 1. Initialize Pinecone
    api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX", "hr-policies")
    
    if not api_key:
        print("❌ PINECONE_API_KEY missing in .env file!")
        return

    pc = Pinecone(api_key=api_key)
    index = pc.Index(index_name)

    # 2. Initialize Embedding Model
    print("⏳ Loading embedding model (this might take a minute)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')

    # 3. Sample Data (Matching the questions in dataset.json)
    sample_docs = [
        {"id": "eval-1", "text": "Employees are entitled to 15 days of paid annual leave per year. Requests must be submitted 7 days in advance.", "source": "HR Policy"},
        {"id": "eval-2", "text": "Remote work is allowed up to 3 days a week with manager approval. Core working hours are 10 AM to 4 PM IST.", "source": "HR Policy"},
        {"id": "eval-3", "text": "Expense reimbursements are processed within 15 business days after approval by the finance department.", "source": "Finance Policy"},
        {"id": "eval-4", "text": "The probation period for all new full-time employees is 3 months, during which performance is reviewed monthly.", "source": "HR Policy"},
        {"id": "eval-5", "text": "Leave requests must be approved by the direct reporting manager. In their absence, the HR department can approve.", "source": "HR Policy"}
    ]

    # 4. Convert to vectors and Upsert
    vectors = []
    for doc in sample_docs:
        vector = model.encode(doc["text"]).tolist()
        vectors.append({
            "id": doc["id"],
            "values": vector,
            "metadata": {"text": doc["text"], "source": doc["source"]}
        })
    
    print(f"📤 Uploading {len(vectors)} documents to Pinecone...")
    
    # Handle both new (documents) and old (vectors) Pinecone API formats
    try:
        index.documents.upsert(documents=vectors)
    except AttributeError:
        index.upsert(vectors=vectors)
        
    print(f"✅ Successfully seeded {len(vectors)} documents into index '{index_name}'!")
    print("🚀 You can now run: python -m evals.run")

if __name__ == "__main__":
    seed_evaluation_db()