"""Create workspace, project, and synthetic case tables."""
from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("workspaces", sa.Column("id", sa.String(36), primary_key=True), sa.Column("name", sa.String(120), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_table("projects", sa.Column("id", sa.String(36), primary_key=True), sa.Column("workspace_id", sa.String(36), sa.ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False), sa.Column("name", sa.String(120), nullable=False), sa.Column("description", sa.Text(), nullable=False, server_default=""), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.UniqueConstraint("workspace_id", "name", name="uq_project_workspace_name"))
    op.create_index("ix_projects_workspace_id", "projects", ["workspace_id"])
    op.create_table("cases", sa.Column("id", sa.String(36), primary_key=True), sa.Column("project_id", sa.String(36), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False), sa.Column("title", sa.String(200), nullable=False), sa.Column("language", sa.String(32), nullable=False), sa.Column("category", sa.String(80), nullable=False), sa.Column("prompt", sa.Text(), nullable=False), sa.Column("candidate_response", sa.Text(), nullable=False), sa.Column("expected_behavior", sa.Text(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_cases_project_id", "cases", ["project_id"])

def downgrade() -> None:
    op.drop_index("ix_cases_project_id", table_name="cases"); op.drop_table("cases")
    op.drop_index("ix_projects_workspace_id", table_name="projects"); op.drop_table("projects")
    op.drop_table("workspaces")
