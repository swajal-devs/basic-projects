from database import base
from sqlalchemy import Column,Integer,Text,String,DateTime
class FileRecord(base):
    __tablename__="File_Records"
    id=Column(Integer,primary_key=True,index=True)
    filename=Column(String)
    stored_filename=Column(String)
    total_pages=Column(Integer)
    extracted_text=Column(Text)
    upload_time=Column(DateTime)