# This file is used for writing all the controller codes (routes code) aka the business logic
import os 
from flask import Flask, render_template, redirect, url_for, request
# from app import app circular import error
from flask import current_app as app # this refers to app.py
from .models import * # connection between controllers and our models file 


@app.route("/")
def home():
    return render_template("home.html")

@app.route("/student_login", methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('pwd')
        user_is_student = Student.query.filter_by(username=username).first()
        if user_is_student:
            if user_is_student:
                if user_is_student.password == pwd:
                    return redirect(url_for(f"/home/{user_is_student.id}"))
                else:
                    return render_template("incorrect_pass.html")
        else:
            return render_template("user_not_exist.html")
    return render_template('student_login.html')

@app.route("/student_register", methods=['GET', 'POST'])
def student_register():
    if request.method =='POST':
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("pwd")
        re_pwd = request.form.get("re_pwd")
        department = request.form.get("department")
        cgpa = request.form.get("cgpa")
        graduation_year = request.form.get("graduation_year")
        resume = request.files.get("resume")
        student_name = Student.query.filter_by(username=username).first()
        student_email = Student.query.filter_by(email=email).first()
        if password == re_pwd:
            if student_email or student_name:
                return render_template("already_exists.html")
            else:
                if resume and resume.filename != '':
                    resume_filename = resume.filename
                    resume_filename = f"{username}_{resume_filename}"
                else:
                    resume_filepath = None
                new_user = Student(username=username, email=email, password=password, department=department, cgpa=cgpa, graduation_year=graduation_year, resume_filename = resume_filename)
                db.session.add(new_user)
                db.session.commit()
                return render_template("account_created.html")
        else:
            return render_template("password_mismatch.html")
    return render_template("student_register.html")

@app.route("/company_login", methods=['GET', 'POST'])
def company_login():
    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('pwd')
        user_is_company = Company.query.filter_by(username=username).first()
        if user_is_company:
                if user_is_company.password == pwd:
                    return redirect(url_for("company_dashboard", id=user_is_company.id))     
                else:
                    return render_template("incorrect_pass.html")
        else:
            return render_template("user_not_exist.html")
    return render_template('company_login.html')

@app.route("/company_register", methods=['GET', 'POST'])
def company_register():
    if request.method =='POST':
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("pwd")
        re_pwd = request.form.get("re_pwd")
        description = request.form.get("description")    
        company_name = Company.query.filter_by(username=username).first()
        company_email = Company.query.filter_by(email=email).first()
        if password == re_pwd:
            if company_email or company_name:
                return render_template("already_exists.html")
            else:
                new_user = Company(username=username, email=email, password=password, description=description)
                db.session.add(new_user)
                db.session.commit()
                return render_template("account_created.html")
        else:
            return render_template("password_mismatch.html")
    return render_template("company_register.html")
    
@app.route("/company_dashboard/<int:id>", methods=["GET"])
def company_dashboard(id):
    company = Company.query.get(id) 
    all_drives = PlacementDrive.query.filter_by(company_id=id).all()    
    return render_template("company_dashboard.html", company_name=company.username, all_drives=all_drives)


