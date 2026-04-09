# This file is used for writing all the controller codes (routes code) aka the business logic
import os 
from flask import Flask, render_template, redirect, url_for, request
# from app import app circular import error
from flask import current_app as app # this refers to app.py
from .models import * # connection between controllers and our models file 
from datetime import date # to convert string date to date
from sqlalchemy import or_, cast, String

# HOME !!!!
@app.route("/")
@app.route("/home")
def home():
    return render_template("home.html")

# STUDENT FUNCTIONS !!!!
# Student Login
@app.route("/student_login", methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('pwd')
        user_is_student = Student.query.filter_by(username=username).first()
        if user_is_student:
                if user_is_student.password == pwd:
                    return redirect(url_for("student_dashboard", student_id=user_is_student.id))   
                else:
                    return render_template("incorrect_pass.html")
        else:
            return render_template("user_not_exist.html")
    return render_template('student_login.html')

# Student Registration 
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
        resume = request.form.get("resume")
        student_name = Student.query.filter_by(username=username).first()
        student_email = Student.query.filter_by(email=email).first()
        if password == re_pwd:
            if student_email or student_name:
                return render_template("already_exists_s.html")
            else:
                new_user = Student(username=username, email=email, password=password, department=department, cgpa=cgpa, graduation_year=graduation_year, resume_filename = resume)
                db.session.add(new_user)
                db.session.commit()
                return render_template("account_created.html")
        else:
            return render_template("password_mismatch.html")
    return render_template("student_register.html")

# Student Dashboard
@app.route("/student_dashboard/<int:student_id>", methods=["GET"])
def student_dashboard(student_id):
    student =Student.query.get(student_id) 
    if student.status == 'approved':
        student = Student.query.filter_by(id=student_id).first()
        companies = Company.query.filter(Company.status.in_(["approved", "pending"])).all()
        applications = Application.query.filter(Application.status.in_(["applied"])).filter_by(id=student_id).all()
        return render_template("student_dashboard.html", companies=companies, applications=applications, student=student)
    elif student.status == 'pending':
        return render_template("approval_pending.html")
    elif student.status == 'rejected':
        return render_template('approval_rejected.html')

# Student views Company along with its Drives
@app.route("/view_company/<int:company_id>")
def student_view_company(company_id):
    company = Company.query.filter_by(id=company_id).first()
    drives = PlacementDrive.query.filter_by(company_id=company_id).all()
    return render_template('student_view_company.html', company = company, drives = drives)

# COMPANY FUNCTIONS !!!!
# Company Login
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

# Company Registration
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
                return render_template("already_exists_c.html")
            else:
                new_user = Company(username=username, email=email, password=password, description=description)
                db.session.add(new_user)
                db.session.commit()
                return render_template("account_created.html")
        else:
            return render_template("password_mismatch.html")
    return render_template("company_register.html")

# Company Dashboard
@app.route("/company_dashboard/<int:id>", methods=["GET"])
def company_dashboard(id):
    company = Company.query.get(id) 
    if company.status == 'approved':
        drives = PlacementDrive.query.filter(PlacementDrive.status.in_(["approved", "pending"])).filter_by(company_id=id).all()
        closed_drives = PlacementDrive.query.filter_by(company_id=id, status='closed').all()
        return render_template("company_dashboard.html", company_name=company.username, drives=drives, id=id, closed_drives=closed_drives)
    elif company.status == 'pending':
        return render_template("approval_pending.html")
    elif company.status == 'rejected':
        return render_template('approval_rejected.html')

# Company Creates New Drive
@app.route("/create_drive/<int:id>", methods=['GET', 'POST'])
def create_drive(id):
    if request.method =='POST':
        drive_name = request.form.get("drive_name")
        job_title = request.form.get("job_title")
        job_description = request.form.get("description")
        eligibility_criteria = request.form.get("criteria")
        location = request.form.get("location") 
        application_deadline = date.fromisoformat(request.form.get("deadline_date"))
        new_drive = PlacementDrive(company_id=id, drive_name=drive_name, job_title=job_title, job_description=job_description, eligibility_criteria=eligibility_criteria, location=location, application_deadline=application_deadline )
        db.session.add(new_drive)
        db.session.commit()
        return redirect(url_for('company_dashboard', id=id))
    return render_template("create_drive.html", id=id)

# Company Views Drive Information # do design left
@app.route("/view_drive/<int:id>/<int:drive_id>", methods=['GET', 'POST'])
def view_drive(id, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=id).first()
    return render_template("view_drive_application.html", drive=drive)

# Company: Student Applications [View Application, Approve, Reject] for Drive
@app.route("/drive_applications/<int:id>/<int:drive_id>", methods=['GET','POST'])
def drive_applications(id, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=id).first()
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template("student_apps_for_drive.html", applications=applications, drive=drive, id=id)

# Company Closes Drive
@app.route("/drive_closed/<int:id>/<int:drive_id>", methods=['GET'])
def drive_closed(id, drive_id):
    drive = PlacementDrive.query.filter_by(id=drive_id).first()
    drive.status = 'closed'
    db.session.commit()
    return render_template('drive_closed.html', id=id, drive_id=drive_id)

# Company searches through drives
@app.route('/search_drives/<int:id>', methods=['GET','POST'])
def search_drives(id):
    query = request.args.get('query')
    search_filter = or_(
    PlacementDrive.drive_name.ilike(f"%{query}%"),
    cast(PlacementDrive.id, String).ilike(f"%{query}%"),
    PlacementDrive.job_title.ilike(f"%{query}%"),
    PlacementDrive.location.ilike(f"%{query}%"))
    results = PlacementDrive.query.filter(PlacementDrive.company_id == id, search_filter).all()
    return render_template('company_search_drives.html', id=id, results=results)

# Company Edits Drive Info
@app.route("/edit_drive/<int:id>/<int:drive_id>", methods=['GET','POST'])

# Company views eachStudent Applications

# Company Shortlists

# Company Selects

# Company Rejects


# ADMIN FUNCTIONS!!!! 

# Admin Login
@app.route("/admin_login", methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        pwd = request.form.get('pwd')
        user_is_admin = Admin.query.filter_by(username=username).first()
        if user_is_admin:
            if user_is_admin:
                if user_is_admin.password == pwd:
                    students = Student.query.filter_by(status="approved").count()
                    drives = PlacementDrive.query.filter_by(status="approved").count()
                    companies = Company.query.filter_by(status="approved").count()
                    return render_template("admin_dashboard.html", students=students, drives=drives, companies=companies)
                else:
                    return render_template("incorrect_pass.html")
        else:
            return render_template("user_not_exist.html")
    return render_template('admin_login.html')

   
# Company Applications: Admin Dashboard
@app.route("/company_applications", methods=['GET'])
def company_applications():
    pending_companies = Company.query.filter_by(status='pending').all()
    return render_template("company_applications.html", pending_companies=pending_companies)

@app.route('/company_details/<int:id>', methods=['GET', 'POST'])
def company_details(id):
    company = Company.query.filter_by(id=id).first()
    return render_template('view_company_application.html', company = company)

@app.route('/company_approved/<int:id>', methods=['GET'])
def company_approved(id):
    company = Company.query.filter_by(id=id).first()
    company.status = 'approved'
    db.session.commit()
    return render_template("approved.html")

@app.route('/company_rejected/<int:id>', methods=['GET'])
def company_rejected(id):
    company = Company.query.filter_by(id=id).first()
    company.status = 'rejected'
    db.session.commit()
    return render_template("approval_rejected.html")

# Student Applications: Admin Dashboard
@app.route("/student_applications", methods=['GET'])
def student_applications():
    pending_students = Student.query.filter_by(status='pending').all()
    return render_template("student_applications.html", pending_students=pending_students)

@app.route('/student_details/<int:id>', methods=['GET', 'POST'])
def student_details(id):
    student = Student.query.filter_by(id=id).first()
    return render_template('view_student_application.html', student=student)

@app.route('/student_approved/<int:id>', methods=['GET'])
def student_approved(id):
    student = Student.query.filter_by(id=id).first()
    student.status = 'approved'
    db.session.commit()
    return render_template("approved.html")

@app.route('/student_rejected/<int:id>', methods=['GET'])
def student_rejected(id):
    student = Student.query.filter_by(id=id).first()
    student.status = 'rejected'
    db.session.commit()
    return render_template("approval_rejected.html")

# Drive Applications: Admin Dashboard
@app.route("/drive_applications", methods=['GET'])
def drive_applications():
    pending_drives = PlacementDrive.query.filter_by(status='pending').all()
    return render_template("drive_applications.html", pending_drives=pending_drives)

@app.route('/drive_details/<int:id>', methods=['GET'])
def drive_details(id):
    drive = PlacementDrive.query.filter_by(id=id).first()
    return render_template('view_drive_application.html', drive=drive)

@app.route('/drive_approved/<int:id>', methods=['GET'])
def drive_approved(id):
    drive = PlacementDrive.query.filter_by(id=id).first()
    drive.status = 'approved'
    db.session.commit()
    return render_template("approved.html")

@app.route('/drive_rejected/<int:id>', methods=['GET'])
def drive_rejected(id):
    drive = PlacementDrive.query.filter_by(id=id).first()
    drive.status = 'rejected'
    db.session.commit()
    return render_template("approval_rejected.html")

# Registered Companies: Admin Dashboard
@app.route("/registered_companies", methods=['GET'])
def registered_companies():
    approved_companies = Company.query.filter_by(status="approved").all()
    return render_template("registered_companies.html", approved_companies=approved_companies)

@app.route("/reg_company_details/<int:id>", methods=['GET'])
def reg_company_details(id):
    company = Company.query.filter_by(id=id).first()
    if company.status == 'approved':
        ongoing_drives = PlacementDrive.query.filter(PlacementDrive.status.in_(["approved", "pending"])).filter_by(company_id=id).all()
        closed_drives = PlacementDrive.query.filter(PlacementDrive.status.in_(["closed"])).filter_by(company_id=id).all()
        return render_template("reg_company_details.html", company=company, ongoing_drives=ongoing_drives, closed_drives=closed_drives)

@app.route('/blacklist_company/<int:id>', methods=['GET', 'POST'])
def blacklist_company(id):
    company = Company.query.filter_by(id=id).first()
    company.status = 'blacklisted'
    db.session.commit()
    return render_template('blacklist_company.html', id=id)

# Registered Students: Admin Dashboard
@app.route("/registered_students", methods=['GET'])
def registered_students():
    approved_students = Student.query.filter_by(status="approved").all()
    return render_template("registered_students.html", approved_students=approved_students)

@app.route('/reg_student_details/<int:id>', methods=['GET', 'POST'])
def reg_student_details(id):
    student = Student.query.filter_by(id=id).first()
    if student.status == 'approved':
        applications = Application.query.filter_by(student_id=id).all()
        return render_template("reg_student_details.html", student=student, applications=applications)

@app.route('/blacklist_student/<int:id>', methods=['GET', 'POST'])
def blacklist_student(id):
    student = Student.query.filter_by(id=id).first()
    student.status = 'blacklisted'
    db.session.commit()
    return render_template('blacklist_student.html', id=id)

# Drives (Ongoing, Closed): Admin Dashboard
@app.route("/drives", methods=['GET'])
def ongoing_drives():
    approved_drives = PlacementDrive.query.filter_by(status="approved").all()
    closed_drives = PlacementDrive.query.filter_by(status="closed").all()
    return render_template("drives.html", approved_drives=approved_drives, closed_drives=closed_drives)









