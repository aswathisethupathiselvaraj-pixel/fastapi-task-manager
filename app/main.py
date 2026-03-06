from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi import Request

app = FastAPI()

# ----------------- Serve frontend -----------------
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# ----------------- User Registration -----------------
users = []

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

@app.post("/register")
def register(user: UserCreate):
    # Check if username exists
    for u in users:
        if u["username"] == user.username:
            raise HTTPException(status_code=400, detail="Username already exists")
    users.append({"username": user.username, "email": user.email, "password": user.password})
    return {"message": "User registered successfully"}

# ----------------- Login -----------------
@app.post("/login")
def login(username: str, password: str):
    for u in users:
        if u["username"] == username and u["password"] == password:
            return {"access_token": f"token-for-{username}", "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

# ----------------- Tasks -----------------
tasks = []
task_id_counter = 1

@app.post("/tasks")
def create_task(task: dict):
    global task_id_counter
    new_task = {"id": task_id_counter, "title": task["title"], "description": task["description"], "completed": False}
    tasks.append(new_task)
    task_id_counter += 1
    return new_task

@app.get("/tasks")
def get_tasks():
    return tasks

@app.put("/tasks/{task_id}")
def complete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            return {"message": "Task marked as completed"}
    raise HTTPException(status_code=404, detail="Task not found")

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return {"message": "Task deleted"}
    raise HTTPException(status_code=404, detail="Task not found")