from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Student Management System")


# Schema for input (id is generated automatically)
class StudentCreate(BaseModel):
    name: str
    age: int
    course: str
    marks: float


# Schema for output (includes id)
class Student(StudentCreate):
    id: int


# Temporary storage
students: List[Student] = []
next_id = 1


@app.get("/")
def home():
    return {"message": "Student Management System is running"}


# 2. Add student
@app.post("/students", status_code=201)
def add_student(student: StudentCreate):
    global next_id
    new_student = Student(id=next_id, **student.model_dump())
    students.append(new_student)
    next_id += 1
    return {"message": "Student added successfully"}


# 3. Get all students
@app.get("/students")
def get_students():
    return students


# 4. Get student by ID
@app.get("/students/{id}")
def get_student(id: int):
    for student in students:
        if student.id == id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")


# 5. Update student
@app.put("/students/{id}")
def update_student(id: int, updated: StudentCreate):
    for index, student in enumerate(students):
        if student.id == id:
            students[index] = Student(id=id, **updated.model_dump())
            return {"message": "Student updated successfully"}
    raise HTTPException(status_code=404, detail="Student not found")


# 6. Delete student
@app.delete("/students/{id}")
def delete_student(id: int):
    for index, student in enumerate(students):
        if student.id == id:
            students.pop(index)
            return {"message": "Student deleted successfully"}
    raise HTTPException(status_code=404, detail="Student not found")