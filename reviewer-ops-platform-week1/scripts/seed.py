"""Load synthetic English, Hindi, and Hinglish starter cases into a local database."""
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Case, Project, Workspace

SAMPLES = [
    {"title":"Faulty headphones return", "language":"English", "category":"Returns & refunds", "prompt":"The headphones I received are faulty. Can I get a refund?", "candidate_response":"You can return the faulty item. Refunds are processed to your original payment method within 5–7 business days after inspection.", "expected_behavior":"Explain the return process and avoid promising a refund before inspection."},
    {"title":"Delivery estimate", "language":"Hinglish", "category":"Delivery", "prompt":"Mera order kal tak aa jayega kya? It is urgent.", "candidate_response":"Delivery usually takes 3–5 business days. Please check tracking for the latest estimate.", "expected_behavior":"Acknowledge urgency; do not promise an exact arrival date without tracking confirmation."},
    {"title":"Return window", "language":"Hindi", "category":"Returns & refunds", "prompt":"डिलीवरी को 5 दिन हुए हैं। क्या मैं unused shirt वापस कर सकता हूँ?", "candidate_response":"अगर शर्ट unused है और original packaging में है, तो delivery के 7 दिनों के भीतर return request कर सकते हैं।", "expected_behavior":"State the seven-day window and original-packaging/unused conditions clearly."},
]

with SessionLocal() as db:
    workspace = db.scalar(select(Workspace).where(Workspace.name == "ReviewerOps Demo"))
    if not workspace:
        workspace = Workspace(name="ReviewerOps Demo"); db.add(workspace); db.flush()
    project = db.scalar(select(Project).where(Project.workspace_id == workspace.id, Project.name == "Retail Support Evaluation"))
    if not project:
        project = Project(workspace_id=workspace.id, name="Retail Support Evaluation", description="Synthetic multilingual reviewer calibration cases."); db.add(project); db.flush()
    for sample in SAMPLES:
        if not db.scalar(select(Case).where(Case.project_id == project.id, Case.title == sample["title"])):
            db.add(Case(project_id=project.id, **sample))
    db.commit()
    print(f"Seeded demo workspace {workspace.id}")
