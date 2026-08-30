from fastapi import FastAPI, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from guardian.audit import AuditTrail
from guardian.agent import run_investigation
import asyncio

app = FastAPI(title="Airflow Guardian Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

audit = AuditTrail()

@app.get("/api/events")
def get_events(limit: int = 100):
    return audit.get_events(limit=limit)

def background_investigation(dag_id: str, task_id: str, run_id: str, scenario: str):
    # Run the async agent in a new event loop
    asyncio.run(run_investigation(dag_id, task_id, run_id, scenario))

@app.post("/api/trigger")
def trigger_agent(background_tasks: BackgroundTasks, scenario: str = "API_FAILURE"):
    dag_id = "self_healing_demo"
    task_id = "extract_data"
    run_id = "manual_trigger"
    background_tasks.add_task(background_investigation, dag_id, task_id, run_id, scenario)
    return {"status": "Agent triggered", "scenario": scenario}

# Mount static files last
import os
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
