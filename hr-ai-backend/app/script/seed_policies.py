# backend/scripts/seed_policies.py
from app.services.rag_service import upsert_policy
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

POLICIES = [
    {
        "id": "leave-annual",
        "title": "Annual Leave Policy",
        "text": "Employees are entitled to 15 days of paid annual leave per calendar year. Leave requests must be submitted at least 7 days in advance via the HR portal. Unused leave does not carry over to the next year.",
        "category": "leave"
    },
    {
        "id": "leave-sick",
        "title": "Sick Leave Policy",
        "text": "Employees receive 10 days of paid sick leave annually. A medical certificate is required for absences exceeding 2 consecutive days. Sick leave can be taken without prior approval in emergencies but must be reported within 24 hours.",
        "category": "leave"
    },
    {
        "id": "remote-work",
        "title": "Remote Work Guidelines",
        "text": "Remote work is permitted up to 3 days per week with direct manager approval. Employees must maintain core working hours of 10:00 AM to 4:00 PM IST. All remote days must be logged in the attendance system.",
        "category": "work-policy"
    },
    {
        "id": "expense-reimbursement",
        "title": "Expense Reimbursement Policy",
        "text": "All business expenses exceeding ₹500 require prior written approval from a department head. Reimbursements are processed within 15 business days of submission. Original receipts are mandatory for all claims.",
        "category": "finance"
    },
    {
        "id": "probation-period",
        "title": "Probation Period Rules",
        "text": "New employees serve a 3-month probation period. During this time, either party may terminate employment with 7 days' notice. Successful completion leads to permanent status with full benefits.",
        "category": "employment"
    },
    {
        "id": "code-of-conduct",
        "title": "Workplace Code of Conduct",
        "text": "All employees must maintain professional behavior. Harassment, discrimination, or violence will result in immediate disciplinary action. Confidentiality of company and client data is strictly enforced.",
        "category": "conduct"
    }
]

if __name__ == "__main__":
    logger.info("🚀 Starting policy seeding...")
    success_count = 0
    
    for p in POLICIES:
        try:
            # ✅ Metadata now includes 'text' and 'title' to match Pinecone schema
            metadata = {
                "text": p["text"],
                "title": p["title"],
                "category": p["category"]
            }
            upsert_policy(p["id"], p["text"], metadata)
            success_count += 1
        except Exception as e:
            logger.error(f"❌ Failed to seed {p['id']}: {e}")
    
    logger.info(f"✅ Seeding complete! {success_count}/{len(POLICIES)} policies upserted.")