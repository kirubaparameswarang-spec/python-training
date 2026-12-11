from uuid import uuid4
from threading import Lock

from fastapi import FastAPI, BackgroundTasks

from ingestion import ingest_documents


app = FastAPI(
    title="Enterprise Document Ingestion API",
    description="Asynchronous multi-format document ingestion",
    version="1.0.0",
)

tasks = {}
task_lock = Lock()


def run_ingestion(task_id):
    with task_lock:
        tasks[task_id] = {
            "status": "running",
            "message": "Document ingestion is in progress.",
        }

    try:
        ingest_documents()

        with task_lock:
            tasks[task_id] = {
                "status": "completed",
                "message": "Document ingestion completed successfully.",
            }

    except Exception as error:
        with task_lock:
            tasks[task_id] = {"status": "failed", "message": str(error)}


@app.post("/ingest", status_code=202)
def start_ingestion(background_tasks: BackgroundTasks):
    task_id = str(uuid4())

    with task_lock:
        tasks[task_id] = {"status": "queued", "message": "Ingestion task accepted."}

    background_tasks.add_task(run_ingestion, task_id)

    return {
        "task_id": task_id,
        "status": "queued",
        "message": "Ingestion started in the background.",
    }


@app.get("/ingest/{task_id}")
def get_ingestion_status(task_id: str):
    with task_lock:
        task = tasks.get(task_id)

    if task is None:
        return {
            "task_id": task_id,
            "status": "not_found",
            "message": "Task ID was not found.",
        }

    return {"task_id": task_id, **task}


@app.get("/")
def home():
    return {"message": "Enterprise Document Ingestion API is running."}
