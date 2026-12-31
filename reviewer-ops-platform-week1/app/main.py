from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Case, Project, Workspace

app = FastAPI(title="ReviewerOps API", version="0.1.0")

class WorkspaceIn(BaseModel): name: str = Field(min_length=1, max_length=120)
class ProjectIn(BaseModel): name: str = Field(min_length=1, max_length=120); description: str = ""
class CaseIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    language: str = Field(min_length=2, max_length=32)
    category: str = Field(min_length=1, max_length=80)
    prompt: str = Field(min_length=1)
    candidate_response: str = Field(min_length=1)
    expected_behavior: str = Field(min_length=1)

@app.get("/health")
def health(): return {"status": "ok"}

@app.post("/api/workspaces", status_code=201)
def create_workspace(payload: WorkspaceIn, db: Session = Depends(get_db)):
    workspace = Workspace(name=payload.name.strip()); db.add(workspace); db.commit(); db.refresh(workspace)
    return {"id": workspace.id, "name": workspace.name, "created_at": workspace.created_at}

@app.get("/api/workspaces")
def list_workspaces(db: Session = Depends(get_db)):
    rows = db.scalars(select(Workspace).order_by(Workspace.created_at)).all()
    return [{"id": row.id, "name": row.name, "created_at": row.created_at} for row in rows]

@app.post("/api/workspaces/{workspace_id}/projects", status_code=201)
def create_project(workspace_id: str, payload: ProjectIn, db: Session = Depends(get_db)):
    if not db.get(Workspace, workspace_id): raise HTTPException(404, "Workspace not found")
    project = Project(workspace_id=workspace_id, name=payload.name.strip(), description=payload.description.strip())
    db.add(project)
    try: db.commit()
    except Exception:
        db.rollback(); raise HTTPException(409, "Project name already exists in this workspace")
    db.refresh(project); return {"id": project.id, "workspace_id": project.workspace_id, "name": project.name, "description": project.description}

@app.get("/api/workspaces/{workspace_id}/projects")
def list_projects(workspace_id: str, db: Session = Depends(get_db)):
    if not db.get(Workspace, workspace_id): raise HTTPException(404, "Workspace not found")
    rows = db.scalars(select(Project).where(Project.workspace_id == workspace_id).order_by(Project.created_at)).all()
    return [{"id": row.id, "workspace_id": row.workspace_id, "name": row.name, "description": row.description} for row in rows]

@app.post("/api/workspaces/{workspace_id}/projects/{project_id}/cases", status_code=201)
def create_case(workspace_id: str, project_id: str, payload: CaseIn, db: Session = Depends(get_db)):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
    if not project: raise HTTPException(404, "Project not found in workspace")
    case = Case(project_id=project.id, **payload.model_dump()); db.add(case); db.commit(); db.refresh(case)
    return {"id": case.id, "project_id": case.project_id, **payload.model_dump(), "created_at": case.created_at}

@app.get("/api/workspaces/{workspace_id}/projects/{project_id}/cases")
def list_cases(workspace_id: str, project_id: str, db: Session = Depends(get_db)):
    project = db.scalar(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
    if not project: raise HTTPException(404, "Project not found in workspace")
    rows = db.scalars(select(Case).where(Case.project_id == project_id).order_by(Case.created_at)).all()
    return [{"id": c.id, "project_id": c.project_id, "title": c.title, "language": c.language, "category": c.category, "prompt": c.prompt, "candidate_response": c.candidate_response, "expected_behavior": c.expected_behavior, "created_at": c.created_at} for c in rows]
