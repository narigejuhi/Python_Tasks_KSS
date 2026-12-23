# FastAPI Student Management System (records stored in a Python list)
# Run:  python server.py     Swagger UI: http://localhost:8000/docs

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

app = FastAPI(title="Student Management System")

# Allow the frontend (port 5001) to call this API (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (cleared when the server restarts)
students = []
current_id = 1


class Student(BaseModel):
    name: str = Field(min_length=1)
    age: int = Field(gt=0, le=120)
    course: str = Field(min_length=1)
    marks: float = Field(ge=0, le=100)


def find_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")


@app.get("/")
def home():
    return {"message": "Student Management System is running"}


# Add student
@app.post("/students")
def add_student(student: Student):
    global current_id
    new_student = {"id": current_id, **student.model_dump()}
    students.append(new_student)
    current_id += 1
    return {"message": "Student added successfully", "data": new_student}


# Get all students
@app.get("/students")
def get_students():
    return {"count": len(students), "data": students}


# Get student by ID
@app.get("/students/{student_id}")
def get_student(student_id: int):
    return find_student(student_id)


# Update student
@app.put("/students/{student_id}")
def update_student(student_id: int, updated: Student):
    student = find_student(student_id)
    student.update(updated.model_dump())
    return {"message": "Student updated successfully", "data": student}


# Delete student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    students.remove(find_student(student_id))
    return {"message": "Student deleted successfully"}


if __name__ == "__main__":
    uvicorn.run("server:app", port=8000, reload=True)
