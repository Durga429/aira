import json

# Simulated system logs
MOCK_LOGS = {
    "NORMAL": "INFO - Starting task\nINFO - Extracted 1000 records\nINFO - Task completed successfully",
    "API_FAILURE": "INFO - Starting task\nERROR - Exception: API Connection Timeout: Upstream service did not respond in 30s\nERROR - Task failed",
    "VOLUME_SPIKE": "INFO - Starting task\nINFO - Attempting to process 15000 records\nERROR - MemoryError: OOM Error: Insufficient memory to process 15000 records in STANDARD profile.\nERROR - Task failed"
}

def get_task_status(dag_id: str, task_id: str, run_id: str) -> str:
    return "failed"

def get_task_logs(dag_id: str, task_id: str, run_id: str, scenario: str = "NORMAL") -> str:
    return MOCK_LOGS.get(scenario, MOCK_LOGS["NORMAL"])

def get_task_runtime(dag_id: str, task_id: str, run_id: str) -> float:
    return 120.5

def get_historical_runtime(dag_id: str, task_id: str) -> float:
    return 25.0

def get_current_data_volume(dag_id: str, task_id: str, run_id: str, scenario: str = "NORMAL") -> int:
    if scenario == "VOLUME_SPIKE":
        return 15000
    return 1000

def get_historical_data_volume(dag_id: str, task_id: str) -> int:
    return 1050

def retry_task(dag_id: str, task_id: str, run_id: str) -> str:
    return "Retry triggered successfully"

def switch_execution_profile(profile_name: str) -> str:
    return f"Profile switched to {profile_name}"
