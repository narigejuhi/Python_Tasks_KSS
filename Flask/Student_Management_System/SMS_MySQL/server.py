# Student Management API (FastAPI + MySQL)
import os

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

app = FastAPI(title="Student Management System")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5001", "http://localhost:5001"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# MySQL: change the username and password here if yours differ
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:root@localhost:3306/student_db")
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    marks = Column(Float, nullable=False)


Base.metadata.create_all(bind=engine)


class StudentIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    age: int = Field(gt=0, le=120)
    course: str = Field(min_length=1, max_length=100)
    marks: float = Field(ge=0, le=100)


class Student(StudentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def find_student(student_id: int, db: Session) -> StudentDB:
    student = db.get(StudentDB, student_id)
    if not student:
        raise HTTPException(404, "Student not found")
    return student


@app.post("/students", status_code=201)
def add_student(data: StudentIn, db: Session = Depends(get_db)):
    db.add(StudentDB(**data.model_dump()))
    db.commit()
    return {"message": "Student added successfully"}


@app.get("/students", response_model=list[Student])
def get_students(db: Session = Depends(get_db)):
    return db.query(StudentDB).order_by(StudentDB.id).all()


@app.get("/students/{student_id}", response_model=Student)
def get_student(student_id: int, db: Session = Depends(get_db)):
    return find_student(student_id, db)


@app.put("/students/{student_id}")
def update_student(student_id: int, data: StudentIn, db: Session = Depends(get_db)):
    student = find_student(student_id, db)
    for key, value in data.model_dump().items():
        setattr(student, key, value)
    db.commit()
    return {"message": "Student updated successfully"}


@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db.delete(find_student(student_id, db))
    db.commit()
    return {"message": "Student deleted successfully"}
