# 📝 Employee Management API

A **FastAPI** application to manage employee records with **JWT authentication** and **MongoDB** as the database.  
This API allows CRUD operations on employee records, department-wise queries, and skill-based searches.

---

## ✨ Features

- **User Authentication**: JWT-based token authentication.
- **Employee Management**: Create, read, update, delete employee records.
- **Skill Management**: Add skills to employees without overwriting existing ones.
- **Department Queries**: Fetch employees by department, sorted by joining date.
- **Salary Analytics**: Get average salary per department.
- **Skill-based Search**: Search employees based on specific skills.

---

## 🛠 Technologies Used

- **Backend**: FastAPI  
- **Database**: MongoDB  
- **Authentication**: JWT (JSON Web Tokens)  
- **Environment Management**: Python `dotenv`  

---

## ⚡ Installation

```bash
1. Clone the Repo

git clone <repository-url>
cd <repository-folder>

2.	**Create a virtual environment**

python -m venv venv
source venv/bin/activate   # Linux/Mac

3.	Install dependencies

pip install -r requirements.txt

4.	Create a .env file in the project root:

MONGO_URL=<your_mongodb_connection_string>
DB_NAME=assessment_db
SECRET_KEY=<your_secret_key>

EX_USER_USERNAME=<your username>
EX_USER_PASSWORD=<your password>

🚀 Running the API

uvicorn main:app --reload

```

# 🔑 API Endpoints

**Authentication**
	•	POST /token – Generate JWT token by providing username & password.

**Employee CRUD**
	•	POST /employees – Create a new employee (JWT required)
	•	GET /employees/{employee_id} – Get employee by ID
	•	PUT /employees/{employee_id} – Update employee fields except skills (JWT required)
	•	PUT /employees/{employee_id}/{skill} – Add a skill to an employee
	•	DELETE /employees/{employee_id} – Delete an employee (JWT required)

**Queries & Analytics**
	•	GET /employees/department/{dpt_name} – Get employees of a department sorted by joining date
	•	GET /employee/avg-salary – Get average salary per department
	•	GET /employees/search/{skill} – Search employees based on a skill


# ⚠️ Notes
	•	All sensitive credentials are stored in .env and never pushed to Git.
	•	The application uses MongoDB ObjectIds, which are converted to strings in API responses.
	•	JWT tokens expire in 45 minutes by default.