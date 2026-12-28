from sqlalchemy import create_engine,String,Column,Integer,Text,DateTime
from sqlalchemy.orm import sessionmaker,declarative_base
DATABASE_URL="sqlite:///./database.db"
engine=create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread":False}
    )
local_session=sessionmaker(bind=engine)
base=declarative_base()
def get_db():
    db=local_session()
    try:
        yield db
    finally:
        db.close()

