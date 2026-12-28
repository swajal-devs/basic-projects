#LIBRARY
from fastapi import FastAPI,File,UploadFile,HTTPException,status,Depends
import os
import shutil
from fastapi.staticfiles import StaticFiles
import uuid
import pymupdf
from datetime import datetime
from sqlalchemy.orm import Session
from models import FileRecord
from database import get_db,base,engine

app=FastAPI()

base.metadata.create_all(bind=engine)

#CONSTANTS
UPLOAD_DIR="uploads"
MAX_FILE_SIZE=1024*1024*20

#UPLOAD FOLDER
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

#FILE MOUNT
app.mount("/pdf",StaticFiles(directory=UPLOAD_DIR),name="pdf")

#HOME API
@app.get("/")
def home():
    return {"message":"Welcome to Agent","status":"running"}

#HEALTH API
@app.get("/health")
def health():
    return {"health":"good"}

#UPLOAD API
@app.post("/upload")
def upload_file(file:UploadFile=File(...),db:Session=Depends(get_db)):
    time=datetime.now()
    file_name=file.filename
    if not file_name.lower().endswith(".pdf"):#.pdf validation by file name
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pdf file Supported"
        )
    file_header=file.file.read(5)
    file.file.seek(0)
    if file_header != b"%PDF-":#pdf validation by file signature
        raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only pdf file Supported"
            )
    file.file.seek(0,2)
    file_size=file.file.tell()
    file.file.seek(0,0)
    if file_size>MAX_FILE_SIZE:#pdf size validation
        raise HTTPException(
            status_code=413,
            detail="too large entity"
        )
    file_code=f"{str(uuid.uuid4())}.pdf"#pdf name change using uuid
    file_path=os.path.join(UPLOAD_DIR,file_code)
    with open (file_path,"wb") as buffer:
        shutil.copyfileobj(file.file,buffer)
    text=""
    with pymupdf.open(os.path.join(UPLOAD_DIR,file_code)) as docs :#extracting pdf text
        pages=len(docs)
        for i in range(pages):
            page=docs[i]
            data=page.get_text()
            text+=data

    #DATABASE UPDATE
    record=FileRecord(filename=file_name,stored_filename=file_code,total_pages=pages,extracted_text=text,upload_time=time)
    db.add(record)
    db.commit()
    db.refresh(record)

        
    return {
                "message":"File Upload Successful",
                "pdf-path":f"127.0.0.1/pdf/{file_code}",
                "pdf-pages":pages,
                "pdf-text":f"{text}"
            } 
