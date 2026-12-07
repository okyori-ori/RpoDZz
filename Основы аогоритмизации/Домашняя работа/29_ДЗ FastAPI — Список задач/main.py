from fastapi import FastAPI, status
from pydantic import BaseModel, Field

app = FastAPI(title="Мой список задач")
tasks: list["TaskCreate"] = []


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    completed: bool = False


@app.get("/")
async def index():
    return {"message": "Мой список задач"}


@app.post("/tasks", status_code=status.HTTP_201_CREATED, response_model=TaskCreate)
async def create_task(task: TaskCreate):
    tasks.append(task)
    return task


@app.get("/tasks", response_model=list[TaskCreate])
async def list_tasks():
    return tasks
