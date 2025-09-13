from fastapi import FastAPI
from fastapi import Depends
from pydantic import BaseModel
from pymongo import MongoClient
from fastapi import Body
from fastapi import HTTPException
import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field, constr, confloat, conlist
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import jwt
import datetime


load_dotenv()


app = FastAPI()

MONGO_URL=os.getenv("MONGO_URL")
DB_NAME=os.getenv("DB_NAME")
SECRET_KEY=os.getenv("SECRET_KEY")


# Database connection :

client = MongoClient(MONGO_URL)
db = client[DB_NAME]         
employees_collection = db["employees"] 

# JWT Thing :
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 45

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Example user to login to get a token 
ex_user = {
    "username": os.getenv("EX_USER_USERNAME"),
    "password": os.getenv("EX_USER_PASSWORD")
}

def create_access_token(data: dict, expires_delta: int = None):
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(
        minutes=expires_delta or ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")
    

#Middle ware
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_access_token(token)
    username = payload.get("sub")
    if username is None:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    return username

# To generate the token first by verifying username and password
@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    if form_data.username != ex_user["username"] or form_data.password != ex_user["password"]:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": ex_user["username"]})
    return {"access_token": token, "token_type": "bearer"}


# Employee Schema

class Employee(BaseModel):
    employee_id: constr(min_length=3) = Field(..., description="Unique employee ID")
    name: constr(min_length=3, max_length=25) = Field(..., description="Name must be 3-25 characters")
    department: constr() = Field(..., description="Department name")
    salary: confloat(gt=0) = Field(..., description="Salary must be a positive number")
    joining_date: constr(pattern=r"^\d{4}-\d{2}-\d{2}$") = Field(..., description="Date in YYYY-MM-DD format")
    skills: conlist(str, min_length=1) = Field(..., description="At least one skill required")


# Endpoint to Create a new employee 
@app.post("/employees")
def create_employee(employee: Employee, user: str = Depends(get_current_user)):
    existing=employees_collection.find_one({"employee_id":employee.employee_id})
    if existing:
        return {"msg":"User already existing"}

    employee_dict=employee.dict()

    try:
        result=employees_collection.insert_one(employee_dict)
        return{"msg":"new employee added "}
    except Exception as err:
        return{"msg":"Error occured"}

# Endpoint to get user on the basis of ID    

@app.get("/employees/{employee_id}")
def get_employee(employee_id:str):
   
    result=employees_collection.find_one({"employee_id":employee_id})

    if not result:
        raise HTTPException(status_code=404, detail=f"Error fetching employee {employee_id},employee_id is not present")

    result["_id"] = str(result["_id"])       #converting objectid of mongodb to string so that ut helps in converting into json easily 

    return result


# Endpoint to delete user based on ID

@app.delete("/employees/{employee_id}")
def delete_employee(employee_id:str,user: str = Depends(get_current_user)):
    try:
        result=employees_collection.delete_one({"employee_id":employee_id})
        # return {"msg":"Employee has been deleted "}
        if result.deleted_count==0:
            return{"msg":"No user found to delete"}
        else:
            return{"msg":"User has been deleted"}
    except Exception as e:
        raise HTTPException(status_code=404,detail=f"Error occured {e}")
    

# End point To update the Fields for an employee except skill cause it is a List
@app.put("/employees/{employee_id}")
def update_employee(employee_id:str,updates:dict=Body(...),user: str = Depends(get_current_user)):
    try:
        result=employees_collection.update_one({"employee_id":employee_id},{"$set":updates})
        if result.matched_count==0:
            return {"msg":"No user found with that id"}
        else:
            return{"msg":"User has been updated"}
    except Exception as e:
        return{"msg":"Error Occurred"}

# To update the skill field of an employee  

@app.put("/employees/{employee_id}/{skill}")
def update_skills(employee_id:str,skill:str):
    results=employees_collection.update_one({"employee_id":employee_id},{"$addToSet":{"skills":skill}})
    if results.matched_count==0:
        return {"msg:User not found"}
    else:
        return {"msg":"User skills are updates"}

# Getting the list of users of the specified department 
@app.get("/employees/department/{dpt_name}")
def getbydep(dpt_name:str):
    pipeline = [
    {"$match": {"department": dpt_name}},
    {"$addFields": {"joining_date": {"$toDate": "$joining_date"}}},       
    {"$sort": {"joining_date": -1}}                                       
]

    employees = list(employees_collection.aggregate(pipeline))

  
    for emp in employees:
        emp["_id"] = str(emp["_id"])         

    return employees

# Endpoint to get the avg-salary for the all departmnets by grouping through department

@app.get("/employee/avg-salary")
def avg_salary_dep():
    results = employees_collection.aggregate([
        {
            "$group": {
                "_id": "$department",               
                "avgSalary": {"$avg": "$salary"}    
            }
        }
    ])
    
 
    output = [{"department": r["_id"], "avgSalary": r["avgSalary"]} for r in results]
    return output

# End point to get the list of employees who has mentioned skill

@app.get("/employees/search/{skill}")
def search_employee_on_skill(skill:str):

    try:
        result=list(employees_collection.find({"skills":{"$in":[skill]}}))

        if not result:
            return {"msg":"No records found based on the skill mentioned"}
        else:
            for emp in result:
                emp["_id"]=str(emp["_id"])
            return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching employees: {str(e)}")

