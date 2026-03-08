from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, nullable=True)
    phoneNumber = Column(String, nullable=True)

    linkedId = Column(Integer, nullable=True)
    linkPrecedence = Column(String, default="primary")

    createdAt = Column(DateTime, default=datetime.utcnow)
    updatedAt = Column(DateTime, default=datetime.utcnow)
    deletedAt = Column(DateTime, nullable=True)