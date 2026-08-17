from database import Base
from sqlalchemy import Column,String,Integer,Boolean
class UserModel(Base):
    __tablename__='User'
    id = Column(Integer,primary_key=True,autoincrement=True)
    username = Column(String(150),nullable=False,unique=True)
    password = Column(String(200),nullable=False)
    role = Column(String(20),nullable=False)
    is_active = Column(Boolean,nullable=False)