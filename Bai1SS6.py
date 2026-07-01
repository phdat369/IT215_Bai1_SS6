from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional
courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]
class BasicCourses(BaseModel):
    code: str
    name: str
    duration: int = Field(gt=0)
    fee: int = Field(ge=0)
app = FastAPI()
@app.get("/courses")
def list_courses():
    return {
        "message": "List Course",
        "data": courses
    }
@app.get("/courses/{course_id}")
def get_detail_course(course_id: int):
    data = next((cou for cou in courses if cou["id"] == course_id),None)
    return {
        "message": "Detail Course",
        "data": data
    }
@app.post("/courses", status_code=status.HTTP_201_CREATED)
def add_course(Course: BasicCourses):
    check_code = next((cou["code"] for cou in courses if cou["code"] == Course.code),None)
    if check_code:
        raise HTTPException (
            status_code=409,
            detail="The course already exists."
        )
    else:
        new_id = {
            "id": max((cou["id"] for cou in courses),default=0)+1,
            **Course.dict()
        }
        courses.append(new_id)
        return {
            "message": "Course added successfully"
        }
@app.put("/courses/{course_id}", status_code=status.HTTP_200_OK)
def update_course(course_id: int, Course: BasicCourses):
    check_id = next((cou for cou in courses if cou["id"] == course_id),None)
    if check_id:
        check_id.update(Course.dict())
        return {
            "message": "Course updated successfully."
        }
    else: 
        raise HTTPException(
            status_code=404,
            detail="ID not found"
        )
@app.delete("/courses/{course_id}",status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    check_id = next((cou for cou in courses if cou["id"] == course_id),None)
    if check_id:
        courses.remove(check_id)
        return {
            "message": "Course deleted successfully."
        }
    else: 
        raise HTTPException(
            status_code=404,
            detail="ID not found"
        )
@app.get("/courses")
def search_course(keyword: Optional[str] = None, min_fee: Optional[int] = None, max_fee: Optional[int] = None):
    if max_fee is not None and max_fee < 0:
        return {"detail":"max_fee không được âm"}
    elif min_fee is not None and min_fee < 0:
        return {"detail":"min_fee không được âm"}
    elif min_fee > max_fee:
        return {"detail":"min_fee không được lớn hơn max_fee"}
    elif keyword is None and max_fee is None and min_fee is None:
        return courses
    list_course = [item for item in courses
        if (keyword is None or keyword.lower() in item["name"].lower()) and (max_fee is None or item["fee"] <= max_fee) and (min_fee is None or item["fee"] >= min_fee)]
    return list_course

