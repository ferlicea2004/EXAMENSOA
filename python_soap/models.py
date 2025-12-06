from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

Base = declarative_base()

class Alumno(Base):
    __tablename__ = 'alumnos'
    id = Column(Integer, primary_key=True)
    matricula = Column(String(64), unique=True, nullable=False)
    nombre = Column(String(128), nullable=False)
    apellido = Column(String(128), nullable=True)

def get_engine():
    db_url = os.environ.get('DATABASE_URL')
    if db_url:
        # Expecting a SQLAlchemy compatible URL (Railway provided MySQL URL can be used)
        return create_engine(db_url)
    # Default to SQLite local file for evaluation
    return create_engine('sqlite:///alumnos.db', echo=False)

engine = get_engine()
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
