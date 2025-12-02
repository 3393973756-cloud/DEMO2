from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Users(Base):
    __tablename__ = "users"

    id = Column(BigInteger, nullable=False, primary_key=True)
    username = Column(String, nullable=False)
    email = Column(String)

