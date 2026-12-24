# Student Management API (FastAPI, in-memory list)
from itertools import count

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Student Management System")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5001", "http://localhost:5001"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary storage: data is lost when the server restarts
students: list[dict] = []
next_id = count(1)


class StudentIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    age: int = Field(gt=0, le=120)
    course: str = Field(min_length=1, max_length=100)
    marks: float = Field(ge=0, le=100)


class Student(StudentIn):
    id: int


def find_student(student_id: int) -> dict:
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(404, "Student not found")


@app.post("/students", status_code=201)
async def add_student(data: StudentIn):
    students.append({"id": next(next_id), **data.model_dump()})
    return {"message": "Student added successfully"}


@app.get("/students", response_model=list[Student])
async def get_students():
    return students


@app.get("/students/{student_id}", response_model=Student)
async def get_student(student_id: int):
    return find_student(student_id)


@app.put("/students/{student_id}")
async def update_student(student_id: int, data: StudentIn):
    find_student(student_id).update(data.model_dump())
    return {"message": "Student updated successfully"}


@app.delete("/students/{student_id}")
async def delete_student(student_id: int):
    students.remove(find_student(student_id))
    return {"message": "Student deleted successfully"}
