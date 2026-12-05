from sqlalchemy import Column, BigInteger, Text, DateTime, func
from app.database import Base


class Credential(Base):
    __tablename__ = "credentials"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    host = Column(Text, nullable=False, default="")
    username = Column(Text, nullable=False, default="")
    password = Column(Text, nullable=False, default="")
    source_file = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())