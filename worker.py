from celery import Celery
import os
from task import run_crew

# Configure Celery
# This assumes Redis is running locally on the default port
broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
result_backend = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery_app = Celery(
    "financial_tasks",
    broker=broker_url,
    backend=result_backend
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(name="analyze_document_task")
def analyze_document_task(query: str, file_path: str):
    """
    Background task to execute the CrewAI financial analysis.
    """
    try:
        # Run the crew synchronously inside the background worker
        result = run_crew(query=query, file_path=file_path)
        
        # CrewOutput is not strictly JSON serializable natively depending on the version.
        # Ensure we return a strict string representation of the final answer.
        return str(result)
        
    except Exception as e:
        # Log the error and raise it so Celery marks the task as failed
        print(f"Error in Celery background task: {e}")
        raise e
