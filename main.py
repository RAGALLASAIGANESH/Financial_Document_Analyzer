from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
import asyncio

from task import analyze_financial_document, verification, investment_analysis, risk_assessment

app = FastAPI(title="Financial Document Analyzer")

from worker import analyze_document_task
from celery.result import AsyncResult
from worker import celery_app
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_financial_document_api(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """Submit financial document for background analysis"""
    
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file for the worker to access
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if not query:
            query = "Analyze this financial document for investment insights"
            
        # Submit the task to Celery instead of running it blockingly
        task = analyze_document_task.delay(query=query.strip(), file_path=file_path)
        
        return {
            "status": "Task submitted successfully",
            "task_id": task.id,
            "query": query,
            "message": "Check the /status/{task_id} endpoint for results.",
            "file_processed": file.filename
        }
        
    except Exception as e:
        # If queuing fails, cleanup right away
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error submitting task: {str(e)}")

@app.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """Check the status of a background analysis task"""
    task_result = AsyncResult(task_id, app=celery_app)
    
    # Task is still processing
    if not task_result.ready():
        return {
            "task_id": task_id,
            "status": task_result.state,
            "result": None
        }
        
    # Task failed
    if task_result.failed():
        return {
            "task_id": task_id,
            "status": "FAILED",
            "error": str(task_result.result)
        }
        
    # Task succeeded
    return {
        "task_id": task_id,
        "status": "SUCCESS",
        "result": task_result.result
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)