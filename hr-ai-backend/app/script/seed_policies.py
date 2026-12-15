# backend/scripts/seed_policies.py
from app.services.rag_service import upsert_policy
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

POLICIES = [
    # Employee-facing
    {"id": "leave-annual", "title": "Annual Leave", "text": "Employees get 15 days paid annual leave. Request via portal 7 days in advance.", "category": "employee"},
    {"id": "remote-work", "title": "Remote Work", "text": "WFH allowed 3 days/week with manager approval. Core hours: 10AM-4PM IST.", "category": "employee"},
    
    # Manager-facing
    {"id": "mgr-approval", "title": "Leave Approval", "text": "Managers must approve/reject leave requests within 48 hours. Max 2 team members on leave simultaneously.", "category": "manager"},
    {"id": "mgr-review", "title": "Performance Reviews", "text": "Quarterly reviews due by 15th of last month. Use standardized form in HR portal.", "category": "manager"},
    
    # HR/Admin-facing
    {"id": "hr-onboard", "title": "Onboarding", "text": "New hires: Day 1 IT setup, Day 2 compliance training, Day 3 manager intro. Complete checklist in 5 days.", "category": "admin"},
    {"id": "hr-compliance", "title": "Data Privacy", "text": "Employee data access restricted to HR + direct manager. Audit log required for all record views.", "category": "admin"},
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