from pydantic import BaseModel, Field


class File(BaseModel):
    path: str = Field(description="Relative path of the file to be created or modified.")
    purpose: str = Field(description="Purpose of this file in the project.")


class Plan(BaseModel):
    name: str = Field(description="Short name for the project.")
    description: str = Field(description="One-paragraph summary of what is being built.")
    techstack: str = Field(description="Tech stack chosen for the project, e.g. 'HTML/CSS/JS'.")
    features: list[str] = Field(description="Key user-facing features.")
    files: list[File] = Field(description="Files that need to exist for this project.")


class ImplementationTask(BaseModel):
    filepath: str = Field(description="Relative path of the file this task targets.")
    task_description: str = Field(description="What to write or change in this file.")


class TaskPlan(BaseModel):
    implementation_steps: list[ImplementationTask] = Field(
        description="Ordered list of implementation tasks, one per file edit."
    )


class CoderState(BaseModel):
    task_plan: TaskPlan
    current_step_idx: int = 0
