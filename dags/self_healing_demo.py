import json
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.models import Variable

default_args = {
    'owner': 'data-platform',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 0,
    'retry_delay': timedelta(minutes=1),
}

dag = DAG(
    'self_healing_demo',
    default_args=default_args,
    schedule_interval=timedelta(minutes=5),
    catchup=False,
    max_active_runs=1,
)

def extract_data(**kwargs):
    scenario = Variable.get("DEMO_SCENARIO", default_var="NORMAL")
    execution_profile = Variable.get("DEMO_EXECUTION_PROFILE", default_var="STANDARD")
    
    print(f"Context -> scenario: {scenario}, profile: {execution_profile}")
    
    if scenario == "API_FAILURE":
        raise Exception("API Connection Timeout: Upstream service did not respond in 30s")
        
    elif scenario == "VOLUME_SPIKE":
        current_volume = 15000
        if execution_profile != "HIGH_VOLUME_PROFILE":
            raise MemoryError(f"OOM Error: Insufficient memory to process {current_volume} records in STANDARD profile.")
        print(f"Processed {current_volume} records (profile: {execution_profile})")
    
    else:
        print("Data extraction completed normally.")

def transform_data(**kwargs):
    print("Transform step running...")

def load_data(**kwargs):
    print("Load step running...")

extract_task = PythonOperator(
    task_id='extract_data',
    python_callable=extract_data,
    provide_context=True,
    dag=dag,
)

transform_task = PythonOperator(
    task_id='transform_data',
    python_callable=transform_data,
    provide_context=True,
    dag=dag,
)

load_task = PythonOperator(
    task_id='load_data',
    python_callable=load_data,
    provide_context=True,
    dag=dag,
)

extract_task >> transform_task >> load_task
