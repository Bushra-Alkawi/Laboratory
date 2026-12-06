
from datetime import datetime
from pythonic import db, login_manager
from flask_login import UserMixin


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    # user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    diagnose = db.Column(db.Text, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True)


    user = db.relationship('User', back_populates='patient')


class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.String(200))
    low = db.Column(db.Float, nullable=True)
    high = db.Column(db.Float, nullable=True)

    # patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)

class TestGroup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    # name = db.Column(db.String(100), nullable=False)
    patient = db.relationship('Patient', backref='test_groups')
    tests = db.relationship('PatientTest', backref='test_group')
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)



class PatientTest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, db.ForeignKey('test.id'), nullable=False)
    test_group_id = db.Column(db.Integer, db.ForeignKey('test_group.id'))
    result = db.Column(db.Float)
    test = db.relationship('Test', backref='patient_tests')


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    fname = db.Column(db.String(25), nullable=False)
    lname = db.Column(db.String(25), nullable=False)
    username = db.Column(db.String(25), unique=True, nullable=False)
    email = db.Column(db.String(125), unique=True, nullable=False)
    mobile = db.Column(db.String(15), unique=True, nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    image_file = db.Column(db.String(20), nullable=False, default="default.png")
    details = db.Column(db.Text, nullable=True)
    gender = db.Column(db.String(10), nullable=True)
    # patients = db.relationship('Patient', backref='user', lazy=True)  # Relationship

    patient = db.relationship('Patient', back_populates='user', uselist=False)



    password = db.Column(db.String(60), nullable=False)
    needs_password_change = db.Column(db.Boolean, default=True)

    roles = db.Column(db.String(150), nullable=False)  # Comma-separated roles

    def __repr__(self):
        return f"User('{self.fname}', '{self.lname}', '{self.username}','{self.email}', '{self.image_file}' , '{self.password}')"
