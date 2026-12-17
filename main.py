# importing all required libraries
from typing import Literal, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Task Tracker")

TaskStatus = Literal["pending", "in_progress", "completed"]


class Task(BaseModel):
    task_id: int
    title: str
    description: str
    status: TaskStatus


class TaskStatusUpdate(BaseModel):
    status: TaskStatus


tasks: list[Task] = []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: Task):
    tasks.append(task)
    return task


@app.get("/tasks", response_model=list[Task])
def list_tasks(status: Optional[TaskStatus] = None):
    if status is not None:
        return [task for task in tasks if task.status == status]
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    for task in tasks:
        if task.task_id == task_id:
            return task
    raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}/status", response_model=Task)
def update_task_status(task_id: int, payload: TaskStatusUpdate):
    for task in tasks:
        if task.task_id == task_id:
            task.status = payload.status
            return task
    raise HTTPException(status_code=404, detail="Task not found")
