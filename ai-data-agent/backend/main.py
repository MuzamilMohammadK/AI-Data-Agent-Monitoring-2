from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
from excel_processor import process_excel
from ai_agent import process_query
from schemas import QueryRequest, QueryResponse, UploadResponse, PreviewResponse
from typing import List

app = FastAPI(title="AI Data Agent")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="Only Excel files allowed")

    # Save temp file
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        session_id = process_excel(temp_path)
        os.remove(temp_path)
        return UploadResponse(session_id=session_id, message="File processed successfully")
    except Exception as e:
        os.remove(temp_path)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/query", response_model=QueryResponse)
async def query_data(request: QueryRequest):
    try:
        result = process_query(request.question, request.session_id)
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/preview/{session_id}", response_model=PreviewResponse)
async def get_preview(session_id: str):
    try:
        from database import get_db_engine, get_all_tables
        from ai_agent import execute_query
        engine = get_db_engine(session_id)
        tables = get_all_tables(engine)
        preview_data = []
        for table in tables:
            df = execute_query(f"SELECT * FROM {table} LIMIT 20;", engine)
            preview_data.append({
                "name": table,
                "columns": df.columns.tolist(),
                "rows": df.to_dict(orient='records'),
                "total_rows": len(execute_query(f"SELECT COUNT(*) FROM {table};", engine))
            })
        return PreviewResponse(tables=preview_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting preview: {str(e)}")
