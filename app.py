from flask import Flask
app = None
from application.database import db # importing my database from the database py file

def create_app(): # defining our app 
    app = Flask(__name__) # creating our Flask object
    app.debug = True # debugger will show us detailed explanation of unhandled errors 
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///campus_portal.sqlite3"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Disable modification tracking (to reduce overhead)
    app.config['SECRET_KEY'] = 'mysecretkey'  # Secret key for session management
    app.config['SECURITY_PASSWORD_SALT'] = 'mysecretsalt'  # Salt for password hashing
    db.init_app(app) #connection between flask app and database 
    app.app_context().push() # to have a common context between the database and this application server to avoid errors
    return app 

app = create_app()
from application.controllers import * # controllers file exists in the application folder

if __name__ == "__main__": # only run this app when we invoke this file, if you import it in another file it wont run
    with app.app_context():
        db.create_all()
        admin = Admin.query.first()
        if admin is None:
            admin = Admin(id = '1', username='Admin 1', email='admin1@gmail.com', password='abc123')
            db.session.add(admin)
            db.session.commit()
    app.run()
