from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import oracledb
import platform
from datetime import datetime

# ✅ Oracle Thick Mode Setup
if platform.system() == "Windows":
    oracledb.init_oracle_client(lib_dir=r"D:\CSP Project\instantclient-basic-windows.x64-18.5.0.0.0dbru\instantclient_18_5")

# ✅ FastAPI App Initialization
app = FastAPI()

# ✅ Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Oracle DB Config
DB_USER = "system"
DB_PASSWORD = "sys"
DB_DSN = "localhost/XE"

# ✅ Utility Function to Handle CLOBs
def to_str(val):
    if val is None:
        return ""
    if hasattr(val, 'read'):
        return val.read()
    return str(val)

# -----------------------------------------------------------------------------------
# 🎯 Career Roadmap API
# -----------------------------------------------------------------------------------

class CareerRequest(BaseModel):
    goal: str

class CareerStep(BaseModel):
    step_number: int
    step_title: str
    description: str
    exam_required: str
    courses: str
    useful_links: str

class CareerRoadmapResponse(BaseModel):
    career_name: str
    steps: List[CareerStep]

@app.post("/career-roadmap", response_model=CareerRoadmapResponse)
def get_career_roadmap(request: CareerRequest):
    print("👉 Received goal from frontend:", repr(request.goal))
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()
        query = """
        SELECT
            LOWER(TRIM(TO_CHAR(career_name))),
            step_number,
            TO_CHAR(NVL(step_title, 'N/A')),
            TO_CHAR(NVL(description, 'N/A')),
            TO_CHAR(NVL(exam_required, 'N/A')),
            TO_CHAR(NVL(courses, 'N/A')),
            TO_CHAR(NVL(useful_links, 'N/A'))
        FROM career_roadmaps
        WHERE LOWER(TRIM(career_name)) = :goal
        ORDER BY step_number
        """
        cursor.execute(query, goal=request.goal.strip().lower())
        rows = cursor.fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="Career goal not found.")

        steps = [
            CareerStep(
                step_number=row[1],
                step_title=to_str(row[2]),
                description=to_str(row[3]),
                exam_required=to_str(row[4]),
                courses=to_str(row[5]),
                useful_links=to_str(row[6])
            ) for row in rows
        ]

        return CareerRoadmapResponse(
            career_name=to_str(rows[0][0]).capitalize(),
            steps=steps
        )

    except oracledb.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()


# -----------------------------------------------------------------------------------
# 📬 Contact Form API
# -----------------------------------------------------------------------------------

# Contact form input model
class ContactMessage(BaseModel):
    name: str
    email: str
    message: str

@app.post("/submit-contact")
def submit_contact(msg: ContactMessage):
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()

        query = """
        INSERT INTO contact_messages (name, email, message, submitted_at)
        VALUES (:1, :2, :3, SYSTIMESTAMP)
        """
        cursor.execute(query, [msg.name, msg.email, msg.message])
        connection.commit()

        return {"message": "Contact submitted successfully!"}

    except oracledb.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()

# Contact form output model
class ContactResponse(BaseModel):
    id: int
    name: str
    email: str
    message: str
    submitted_at: datetime

@app.get("/get-contacts", response_model=List[ContactResponse])
def get_contacts():
    try:
        connection = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        cursor = connection.cursor()

        query = """
        SELECT id, name, email, message, submitted_at
        FROM contact_messages
        ORDER BY submitted_at DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()

        return [
            ContactResponse(
                id=row[0],
                name=row[1],
                email=row[2],
                message=row[3],
                submitted_at=row[4]
            ) for row in rows
        ]

    except oracledb.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")

    finally:
        if 'cursor' in locals(): cursor.close()
        if 'connection' in locals(): connection.close()
