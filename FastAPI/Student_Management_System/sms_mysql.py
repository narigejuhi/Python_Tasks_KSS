
# ============================================================
# STUDENT MANAGEMENT SYSTEM (CRUD) - MySQL Version
# pip install fastapi uvicorn sqlalchemy pymysql
# ============================================================

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# App
# ------------------------------------------------------------

app = FastAPI()

# ------------------------------------------------------------
# MySQL Configuration
# ------------------------------------------------------------

DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/student_db"

engine = create_engine(DATABASE_URL)       # Connect to MySQL

SessionLocal = sessionmaker(bind=engine)   # Create database session

Base = declarative_base()                  # Create base class


# ------------------------------------------------------------
# Table Model
# ------------------------------------------------------------

class StudentDB(Base):
    __tablename__ = "students"             # Table name

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255))
    age = Column(Integer)
    course = Column(String(255))
    marks = Column(Integer)


# Create table
Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# Schema (Pydantic)
# ------------------------------------------------------------

class Student(BaseModel):
    name: str
    age: int
    course: str
    marks: int


# ------------------------------------------------------------
# DB Dependency
# ------------------------------------------------------------

def get_db():
    db = SessionLocal()                    # Open database session
    try:
        yield db
    finally:
        db.close()                          # Close session


# ------------------------------------------------------------
# Home
# ------------------------------------------------------------

@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management System"}


# ------------------------------------------------------------
# CREATE STUDENT
# ------------------------------------------------------------

@app.post("/students")
def create_student(student: Student, db: Session = Depends(get_db)):

    new_student = StudentDB(
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks
    )

    db.add(new_student)                     # Add student
    db.commit()                             # Save data
    db.refresh(new_student)                 # Get generated ID

    return {"message": "Student added successfully"}


# ------------------------------------------------------------
# READ ALL STUDENTS
# ------------------------------------------------------------

@app.get("/students")
def get_all_students(db: Session = Depends(get_db)):

    students = db.query(StudentDB).all()    # Fetch all students

    return {
        "count": len(students),
        "data": students
    }


# ------------------------------------------------------------
# READ STUDENT BY ID
# ------------------------------------------------------------

@app.get("/students/{id}")
def get_student(id: int, db: Session = Depends(get_db)):

    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student


# ------------------------------------------------------------
# UPDATE STUDENT
# ------------------------------------------------------------

@app.put("/students/{id}")
def update_student(id: int, updated: Student, db: Session = Depends(get_db)):

    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    student.name = updated.name
    student.age = updated.age
    student.course = updated.course
    student.marks = updated.marks

    db.commit()                             # Save changes
    db.refresh(student)

    return {"message": "Student updated successfully", "data": student}


# ------------------------------------------------------------
# DELETE STUDENT
# ------------------------------------------------------------

@app.delete("/students/{id}")
def delete_student(id: int, db: Session = Depends(get_db)):

    student = db.query(StudentDB).filter(StudentDB.id == id).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)                      # Delete student
    db.commit()                             # Save deletion

    return {"message": "Student deleted successfully"}
