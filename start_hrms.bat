@echo off

echo Starting HRMS System...

cd C:\Users\Yash\Desktop\hrms_project

call venv\Scripts\activate

start http://127.0.0.1:8000/admin/login/

python manage.py runserver

pause
