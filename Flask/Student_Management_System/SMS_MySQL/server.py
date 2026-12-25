"""FastAPI backend: uvicorn server:app --reload --port 8000"""
from itertools import count
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Student Management System")


class Student(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, populate_by_name=True)

    name: str = Field(min_length=1)
    age: int = Field(ge=1, le=100)
    branch: str = Field(min_length=1)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    gender: Literal["Male", "Female", "Other"]
    class_name: str = Field(min_length=1, alias="class")
    language: str = Field(min_length=1)
    course: str = Field(min_length=1)
    marks: float = Field(ge=0, le=100)


ids = count(1)
students: list[dict] = []

for row in [
    ("Pujitha", 20, "CSE", "puji@gmail.com", "Female", "CSE-A", "Python, Java", "Python", 88),
    ("Vaishnavi", 19, "IT", "vaishu@gmail.com", "Female", "IT-B", "Python, SQL", "Data Science", 92),
    ("Gouri shree", 21, "ECE", "gouri@gmail.com", "Female", "ECE-A", "C, C++", "Embedded Systems", 67),
    ("Vijay", 20, "CSE", "vijju@gmail.com", "Male", "CSE-B", "Java, JavaScript", "Web Development", 81),
]:
    keys = ["name", "age", "branch", "email", "gender", "class", "language", "course"]
    students.append({"id": next(ids), **dict(zip(keys, row))})


def find(student_id: int) -> dict:
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(404, "Student not found")


@app.post("/students", status_code=201)
def add_student(data: Student):
    students.append({"id": next(ids), **data.model_dump(by_alias=True)})
    return {"message": "Student added successfully"}


@app.get("/students")
def get_students():
    return students


@app.get("/students/{student_id}")
def get_student(student_id: int):
    return find(student_id)


@app.put("/students/{student_id}")
def update_student(student_id: int, data: Student):
    find(student_id).update(data.model_dump(by_alias=True))
    return {"message": "Student updated successfully"}


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    students.remove(find(student_id))
    return {"message": "Student deleted successfully"}