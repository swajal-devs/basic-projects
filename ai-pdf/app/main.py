#LIBRARY
from fastapi import FastAPI,File,UploadFile,HTTPException,status,Depends
import os
import shutil
from fastapi.staticfiles import StaticFiles
import uuid
import pymupdf
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session
from models import FileRecord
from database import get_db,base,engine
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5501"],
    allow_credentials=True,
    allow_methods="*",
    allow_headers="*"
)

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

    #.pdf validation by file name
    if not file_name.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pdf file Supported"
        )
    file_header=file.file.read(5)
    file.file.seek(0)

    #pdf validation by file signature
    if file_header != b"%PDF-":
        raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Only pdf file Supported"
            )
    file.file.seek(0,2)
    file_size=file.file.tell()
    file.file.seek(0,0)

    #pdf size validation
    if file_size>MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="too large entity"
        )
    
    #pdf name change using uuid
    file_code=f"{str(uuid.uuid4())}.pdf"
    file_path=os.path.join(UPLOAD_DIR,file_code)
    with open (file_path,"wb") as buffer:
        shutil.copyfileobj(file.file,buffer)
    text=""

    #extracting pdf text
    with pymupdf.open(os.path.join(UPLOAD_DIR,file_code)) as docs :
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

#DISPALY ALL FILE RECORD
@app.get("/documents/get")
def display_files(db:Session=Depends(get_db)):
    records=db.query(FileRecord).all()
    if not records:
        raise HTTPException(
            status_code=404,
            detail="no record found"
        )
    return {
        "message":"records found",
        "records":[{
            "id":file.id,
            "filename":file.filename,
            "pages":file.total_pages,
            "uploadtime":file.upload_time
            } for file in records]
    }

#GET ONE DOCUMENT
@app.get("/documents/get/{id_no}")
def get_onedoc(id_no:int,db:Session=Depends(get_db)):
    records=db.query(FileRecord).filter(FileRecord.id==id_no).first()
    if not records:
        raise HTTPException(
            status_code=404,
            detail="no record found"
        )
    return{
        "message":"record foud",
        "data":records
    }

#DELETE A DOCUMENT 
@app.delete("/documents/del/{id_no}")
def get_onedoc(id_no:int,db:Session=Depends(get_db)):
    records=db.query(FileRecord).filter(FileRecord.id==id_no).first()
    if not records:
        raise HTTPException(
            status_code=404,
            detail="no record found"
        )
    file_path=f"{UPLOAD_DIR}/{records.stored_filename}"
    os.remove(file_path)
    db.delete(records)
    db.commit()
    return {
        "message":"file deletion successful"
    }

# SEARCH FOR TEXT IN DOCUMENTS
@app.get("/documents/search")
def search_doc(q:str,db:Session=Depends(get_db)):
    text=q.strip()
    if text:
        data=select(FileRecord).where(FileRecord.extracted_text.ilike(f"%{text}%"))
        records = db.scalars(data).all()
        return [
            {"id":record.id,
            "filename":record.filename,
            "total_pages":record.total_pages
            } for record in records
        ]
    raise HTTPException(
        status_code=404,
        detail="enter valid search"
    )
