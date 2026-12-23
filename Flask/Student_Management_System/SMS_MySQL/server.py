# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - MySQL Version
# pip install -r requirements.txt
# First run in MySQL:  CREATE DATABASE student_db;
# ============================================================

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# 🚀 App
# ------------------------------------------------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------------------------------------
# 🗄️ MySQL Configuration (change password if yours differs)
# ------------------------------------------------------------
DATABASE_URL = "mysql+pymysql://root:root@localhost:3306/student_db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Table Model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)  # auto increment
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    marks = Column(Float, nullable=False)

Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Schemas (Pydantic)
# ------------------------------------------------------------
class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    age: int = Field(gt=0, le=120)
    course: str = Field(min_length=1, max_length=100)
    marks: float = Field(ge=0, le=100)

class Student(StudentCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ------------------------------------------------------------
# 🔌 DB Dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def find_student(student_id: int, db: Session):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

# ------------------------------------------------------------
# 🏠 Home
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "FastAPI + MySQL Student Management System 🚀"}

# ✅ CREATE
@app.post("/students")
def add_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = StudentDB(**student.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)
    return {"message": "Student added successfully",
            "data": Student.model_validate(new_student)}

# ✅ READ ALL
@app.get("/students")
def get_all(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return {"count": len(students),
            "data": [Student.model_validate(s) for s in students]}

# ✅ READ ONE
@app.get("/students/{student_id}")
def get_one(student_id: int, db: Session = Depends(get_db)):
    return Student.model_validate(find_student(student_id, db))

# ✅ UPDATE
@app.put("/students/{student_id}")
def update_student(student_id: int, updated: StudentCreate, db: Session = Depends(get_db)):
    student = find_student(student_id, db)
    for key, value in updated.model_dump().items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return {"message": "Student updated successfully",
            "data": Student.model_validate(student)}

# ✅ DELETE
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    db.delete(find_student(student_id, db))
    db.commit()
    return {"message": "Student deleted successfully"}
