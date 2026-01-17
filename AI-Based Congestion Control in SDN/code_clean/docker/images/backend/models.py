from sqlalchemy import Column, Integer, Float, String, DateTime, Text, Boolean, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="viewer")
    twofa_secret = Column(String, default="")

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True)
    ts = Column(DateTime, default=datetime.utcnow)
    util = Column(Float)
    queue = Column(Float)
    bandwidth = Column(Float)
    label = Column(Integer)

class Policy(Base):
    __tablename__ = "policies"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    content = Column(Text)
    status = Column(String, default="active")
    created_by = Column(String, default="system")       # ✅ Added
    approved_by = Column(String, default="")            # ✅ Added
    created_at = Column(DateTime, default=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)

def init_db(url="sqlite:////app/data/db.sqlite3"):
    engine = create_engine(url, echo=False, future=True)
    Base.metadata.create_all(engine)
    return engine

def make_session(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)
