Create Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows

Install Requirements
pip install -r requirements.txt

Create .env File

Database Setup
python manage.py makemigrations
python manage.py migrate

 Run the Server
python manage.py runserver

Running Test Cases
Django default:
python manage.py test

Pytest:
pytest

Authentication
Method	Endpoint	Description
POST	/api/auth/login/	Login using JWT
POST	/api/auth/register/	Register user

Vendor APIs
Method	Endpoint	Description
POST	/api/vendors/	Create vendor
GET	/api/vendors/	List vendors
GET	/api/vendors/<id>/	Vendor details

 Submissions APIs
Method	Endpoint	Description
POST	/api/submissions/	Submit responses
GET	/api/bank/<bank_id>/submissions/	Bank-scoped submissions
GET	/api/submissions/<id>/	Submission details

Design Decisions & Trade-offs
✔ Multi-Tenancy

Every request is bound to a bank_id

Queries are filtered by tenant

Avoids cross-bank data leakage

Risk Engine

Dynamic scoring (1–5 scale)

Boolean → numeric mapping

Weighted average formula

Error Handling

Unified response format:

{
  "status": false,
  "message": "Error message",
  "data": null
}

Testing Strategy

Model tests

Service layer tests

API endpoint tests

Authentication tests

API Documentation

Swagger UI:

/swagger/
/redoc/
