import secrets
from PIL import Image
import os
from pythonic.models import User, Test, Patient, PatientTest, TestGroup, Employee, Doctor
from flask import render_template, url_for, flash, redirect, request, send_from_directory
from flask_ckeditor import upload_success, upload_fail

from pythonic.forms import ( RegistrationForm, LoginForm,
                             UpdateProfileForm, UpdateUserForm, AddUserForm, TestForm, UpdateTestForm)
from pythonic import app, bcrypt, db
from flask_login import (
    login_required,
    login_user,
    current_user,
    logout_user,
    login_required,
)

from wtforms.validators import ValidationError
from functools import wraps
from flask_admin.contrib.sqla import ModelView

from flask_admin import Admin, expose
from sqlalchemy import or_


# Initialize Flask-Admin
admin = Admin(app, name='My Admin', template_mode='bootstrap3')

# Add views for your models
admin.add_view(ModelView(Patient, db.session))
admin.add_view(ModelView(Test, db.session))
admin.add_view(ModelView(User, db.session))
admin.add_view(ModelView(TestGroup, db.session))
admin.add_view(ModelView(PatientTest, db.session))

def requires_roles(*roles):
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            user_roles = current_user.roles.split(',')
            if not any(role in user_roles for role in roles):
                return "Permission denied", 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def save_picture(form_picture, path, output_size=None):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_name = random_hex + f_ext
    picture_path = os.path.join(app.root_path, path, picture_name)
    i = Image.open(form_picture)
    if output_size:
        i.thumbnail(output_size)
    i.save(picture_path)
    return picture_name

def delete_picture(picture_name, path):
    picture_path = os.path.join(app.root_path, path , picture_name)
    try:
        os.remove(picture_path)
    except:
        pass

@app.route('/files/<path:filename>')
def uploaded_files(filename):
    path = os.path.join(app.root_path, 'static/media')
    return send_from_directory(path, filename)

@app.route('/upload', methods=['POST'])
def upload():
    f = request.files.get('upload')
    extension = f.filename.split('.')[-1].lower()
    if extension not in ['jpg', 'gif', 'png', 'jpeg']:
        return upload_fail(message='File extension not allowed!')
    random_hex = secrets.token_hex(8)
    image_name = random_hex+extension
    f.save(os.path.join(app.root_path, 'static/media', image_name))
    url = url_for('uploaded_files', filename=image_name)
    return upload_success(url, filename=image_name)


@app.route("/")
@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return render_template("about.html", title="About")

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode(
            "utf-8"
        )
        user = User(
            fname=form.fname.data,
            lname=form.lname.data,
            email=form.email.data,
            mobile=form.mobile.data,
            birth_date=form.birth_date.data,
            password=hashed_password,
            roles='manager'
        )
        user_id = User.query.count() +1
        user.username = user.fname +'_' + str(user_id)
        db.session.add(user)
        db.session.commit()
        flash(f"Account created successfully for {user.username}", "purple")
        return redirect(url_for("login"))
    return render_template("register.html", title="Register", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    form = LoginForm()
    if form.validate_on_submit():
        username_input = form.username.data.strip()
        user = User.query.filter_by(username=username_input).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)

            if user.needs_password_change:
                return redirect(url_for('change_password'))
            else:
                next_page = request.args.get("next")
                return redirect(next_page) if next_page else redirect(url_for("home"))
        else:
            flash("Login Unsuccessful. Please check credentials", "pink")
    return render_template("login.html", title="Login", form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("home"))

@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    return render_template("dashboard.html", title="Dashboard", active_tab=None)


@app.route("/dashboard/profile", methods=["GET", "POST"])
@login_required
def profile():
    profile_form = UpdateProfileForm()
    if profile_form.validate_on_submit():
        if profile_form.picture.data:
            picture_file = save_picture(profile_form.picture.data, 'static/user_pics', output_size=(150,150))
            current_user.image_file = picture_file
        current_user.email = profile_form.email.data
        current_user.mobile = profile_form.mobile.data
        current_user.birth_date = profile_form.birth_date.data
        current_user.details = profile_form.details.data
        db.session.commit()
        flash("Your profile has been updated", "purple")
        return redirect(url_for("profile"))
    elif request.method == "GET":
        profile_form.email.data = current_user.email
        profile_form.mobile.data = current_user.mobile
        profile_form.birth_date.data = current_user.birth_date

        profile_form.details.data = current_user.details
    image_file = url_for("static", filename=f"user_pics/{current_user.image_file}")
    return render_template(
        "profile.html",
        title="Profile",
        profile_form=profile_form,
        image_file=image_file,
        active_tab="profile",
    )


@app.route("/dashboard/new_patient", methods=["GET", "POST"])
@requires_roles('manager','employee')
def new_patient():
    form = AddUserForm()
    if form.validate_on_submit():
        user = User(
            fname=form.fname.data,
            lname=form.lname.data,
            # username = form.username.data,
            email=form.email.data,
            mobile=form.mobile.data,
            birth_date=form.birth_date.data,
            gender=form.gender.data,

            roles= 'patient'
        )

        hashed_password = bcrypt.generate_password_hash(user.fname + '_' + user.lname).decode(
            "utf-8"
        )
        user.password = hashed_password 
        user_id = User.query.count() +1
        user.username = user.fname +'_' + str(user_id)
    
        db.session.add(user)
        db.session.commit()

        patient = Patient(
            name = user.username,
            user_id = user.id
        )

        db.session.add(patient)
        db.session.commit()
        flash(f"Patient: {user.username} has been added successfully", "purple")
        flash(f"Patient password is {user.fname}_{user.lname}", "purple")

        
    return render_template("new_patient.html", title="New Patient", form=form, active_tab="new_patient",
)



@app.route("/dashboard/delete_patient/<int:user_id>/<int:patient_id>", methods=["POST","GET"])
@requires_roles('manager','employee')
def delete_patient(user_id,patient_id):
    # test_form = UpdateTestForm()
    user = User.query.filter_by(id=user_id).first()

    patient = Patient.query.filter_by(id=patient_id).first()
    test_groups = TestGroup.query.filter_by(patient_id=patient_id).all()

    if patient and user:
        if test_groups:
            for test_group in test_groups:

                patient_tests = PatientTest.query.filter_by(test_group_id=test_group.id).all()
                if patient_tests:            
                    for patient_test in patient_tests:
                        db.session.delete(patient_test)
                        
                db.session.delete(test_group)



        # TestGroup.query.filter(patient_id=patient_id).delete()

        db.session.delete(patient)
        db.session.delete(user)
        db.session.commit()

        flash(f"Patient: {patient.name} deleted successfully", "purple")
        return redirect(url_for("view_patients"))



@app.route("/dashboard/view_patients")
@requires_roles('manager','employee','patient','doctor')
def view_patients():

    users = User.query.filter_by(roles='patient').all()
    patients = Patient.query.all()

    if 'patient' in current_user.roles:
        # patient = Patient.query.filter_by(id = current_user.patient.id)

        return redirect(url_for('view_test_group',patient_id = current_user.patient.id) )

    return render_template("view_patients.html",
                            title = "View Patients", 
                            patients = patients,
                            users = users,
                            active_tab="view_patients",
                            
                            )

@app.route("/dashboard/patient/<int:user_id>", methods=["GET", "POST"])
@requires_roles('manager','employee','doctor')
def patient(user_id):
    user_form = UpdateUserForm()
    user = User.query.filter_by(id=user_id).first()
    patient = Patient.query.filter_by(user_id=user_id).first()
    user_form.user_id.data = user.id  # Set user ID in the hidden field
    if user_form.validate_on_submit():
        if user_form.picture.data:
            picture_file = save_picture(user_form.picture.data, 'static/user_pics', output_size=(150,150))
            user.image_file = picture_file
        user.username = user_form.username.data
        user.email = user_form.email.data
        user.mobile = user_form.mobile.data
        user.birth_date = user_form.birth_date.data
        user.details = user_form.details.data

        patient.name = user_form.username.data
        patient.user_id = user_id

        db.session.commit()
        flash("Patient information updated", "purple")
        return redirect(url_for("patient",user_id=user.id))
    elif request.method == "GET":
        user_form.username.data = user.username
        user_form.email.data = user.email
        user_form.mobile.data = user.mobile
        user_form.birth_date.data = user.birth_date
        user_form.details.data = user.details

    image_file = url_for('static', filename='user_pics/'+user.image_file)
    return render_template(
        "patient.html",
        title=user.username,
        user_form=user_form,
        user=user,
        image_file=image_file,
        active_tab="view_patients",
    )


@app.route("/dashboard/new_employee", methods=["GET", "POST"])
@requires_roles('manager')
def new_employee():
    form = AddUserForm()
    if form.validate_on_submit():
        user = User(
            fname=form.fname.data,
            lname=form.lname.data,
            # username = form.username.data,
            email=form.email.data,
            mobile=form.mobile.data,
            birth_date=form.birth_date.data,
            gender=form.gender.data,

            roles= 'employee'
        )

        hashed_password = bcrypt.generate_password_hash('emp_'+user.fname + '_' + user.lname).decode(
            "utf-8"
        )
        user.password = hashed_password 
        user_id = User.query.count() +1
        user.username = 'emp_'+user.fname +'_' + str(user_id)
    
        db.session.add(user)
        db.session.commit()

        employee = Employee(
            name = user.username,
            user_id = user.id
        )

        db.session.add(employee)
        db.session.commit()
        flash(f"Employee: {user.username} has been added successfully", "purple")
        flash(f"Employee password is emp_{user.fname}_{user.lname}", "purple")

    return render_template("new_employee.html", title="New employee", form=form, active_tab="new_employee",
)



@app.route("/dashboard/delete_employee/<int:user_id>", methods=["POST","GET"])
@requires_roles('manager')
def delete_employee(user_id):
    # test_form = UpdateTestForm()
    emp = Employee.query.filter_by(user_id=user_id).first()

    user = User.query.filter_by(id=user_id).first()


    if emp and user:
        db.session.delete(emp)
        db.session.delete(user)
        db.session.commit()

        flash(f"Employee: {emp.name} deleted successfully", "purple")
        return redirect(url_for("view_employees"))


@app.route("/dashboard/view_employees")
@requires_roles('manager')
def view_employees():

    users = User.query.filter_by(roles='employee').all()
    employees = Employee.query.all()
    return render_template("view_employees.html",
                            title = "View employees", 
                            employees = employees,
                            users = users,
                            active_tab="view_employees",
                            
                            )

@app.route("/dashboard/employee/<int:user_id>", methods=["GET", "POST"])
@requires_roles('manager')
def employee(user_id):
    user_form = UpdateUserForm()
    user = User.query.filter_by(id=user_id).first()
    employee = Employee.query.filter_by(user_id=user_id).first()
    user_form.user_id.data = user.id  # Set user ID in the hidden field
    if user_form.validate_on_submit():
        if user_form.picture.data:
            picture_file = save_picture(user_form.picture.data, 'static/user_pics', output_size=(150,150))
            user.image_file = picture_file
        user.username = user_form.username.data
        user.email = user_form.email.data
        user.mobile = user_form.mobile.data
        user.birth_date = user_form.birth_date.data
        user.details = user_form.details.data

        employee.name = user_form.username.data
        employee.user_id = user_id

        db.session.commit()
        flash("Employee information updated", "purple")
        return redirect(url_for("employee",user_id=user.id))
    elif request.method == "GET":
        user_form.username.data = user.username
        user_form.email.data = user.email
        user_form.mobile.data = user.mobile
        user_form.birth_date.data = user.birth_date
        user_form.details.data = user.details

    image_file = url_for('static', filename='user_pics/'+user.image_file)
    return render_template(
        "employee.html",
        title=user.username,
        user_form=user_form,
        user=user,
        image_file=image_file,
        active_tab="view_employees",
    )


@app.route("/dashboard/new_test", methods=["GET", "POST"])
@requires_roles('manager')
def new_test():
    form = TestForm()
    if form.validate_on_submit():

        new_test = Test(
            name=form.name.data,
            description = form.description.data,
            low=form.low.data,
            high=form.high.data,
        )
        # role = Role.query.filter_by(id=request.form['options']).first()
        db.session.add(new_test)
        db.session.commit()
        flash(f"Test {form.name.data} created successfully", "purple")
    return render_template("new_test.html", title="New Test", form=form, active_tab="new_test",
)



@app.route("/dashboard/view_all_tests")
@requires_roles('manager','employee','patient','doctor')
def view_all_tests():
    tests = Test.query.all()
    return render_template("view_all_tests.html",
                            title = "View Tests", 
                            tests = tests,
                            active_tab="view_all_tests",
                            
                            )



@app.route("/dashboard/test/<int:test_id>", methods=["GET", "POST"])
@requires_roles('manager')
def test(test_id):
    test_form = UpdateTestForm()
    test = Test.query.filter_by(id=test_id).first()

    test_form.test_id.data = test.id  # Set user ID in the hidden field
    if test_form.validate_on_submit():
       
        test.name = test_form.name.data
        test.description = test_form.description.data
        test.low = test_form.low.data
        test.high = test_form.high.data


        db.session.commit()
        flash("Test updated", "purple")
        return redirect(url_for("test",test_id=test.id))
    elif request.method == "GET":
        test_form.name.data = test.name
        test_form.description.data = test.description
        test_form.low.data = test.low
        test_form.high.data = test.high

    return render_template(
        "test.html",
        title=test.name,
        test_form=test_form,
        test=test,
        active_tab="view_tests",
    )





@app.route("/dashboard/delete_test/<int:test_id>", methods=["POST"])
@requires_roles('manager')
def delete_test(test_id):
    # test_form = UpdateTestForm()
    test = Test.query.filter_by(id=test_id).first()

    if test:
        db.session.delete(test)
        db.session.commit()

        flash(f"{test.name} Test deleted successfully", "purple")
        return redirect(url_for("view_all_tests"))


@app.route('/dashboard/create_test_group/<int:patient_id>', methods=['GET', 'POST'])

# @requires_roles('manager')
# back
def create_test_group(patient_id):
    patient = Patient.query.get(patient_id)
    tests = Test.query.all()
    
    if request.method == 'POST':
        # group_date = request.form['group_name']
        new_group = TestGroup(patient_id=patient.id)
        db.session.add(new_group)
        db.session.commit()

        selected_test_ids = request.form.getlist('test_ids')
        for test_id in selected_test_ids:
            new_patient_test = PatientTest(test_id=test_id, test_group=new_group)
            db.session.add(new_patient_test)

        db.session.commit()
        flash('Test group created successfully!', "purple")
        return redirect(url_for('view_test_group',patient_id=patient.id))
    
    return render_template('create_test_group.html', patient=patient, tests=tests, active_tab="view_patients",)




@app.route("/dashboard/delete_test_group/<int:test_group_id>", methods=["POST","GET"])
# @requires_roles('manager','employee')
# back
def delete_test_group(test_group_id):
    # test_form = UpdateTestForm()
    test_group = TestGroup.query.filter_by(id=test_group_id).first()

    if test_group:
            patient_tests = PatientTest.query.filter_by(test_group_id=test_group.id).all()
            if patient_tests:            
                for patient_test in patient_tests:
                    db.session.delete(patient_test)
                        
            db.session.delete(test_group)
            db.session.commit()

            flash(f"Test group deleted successfully", "purple")
            return redirect(url_for("view_test_group", patient_id = test_group.patient_id))


@app.route('/dashboard/view_test_group/<int:patient_id>')
# @requires_roles('manager')
# back
def view_test_group(patient_id):
    patient = Patient.query.get(patient_id)
    test_groups = TestGroup.query.filter_by(patient_id=patient_id).all()
    
    return render_template('view_test_group.html', patient=patient, test_groups=test_groups,
                            active_tab="view_patients",)




@app.route('/assign_results/<int:patient_id>/<int:group_id>', methods=['GET', 'POST'])
@requires_roles('manager','employee')
def assign_results(patient_id,group_id):
    patient = Patient.query.get(patient_id)
    # test_groups = TestGroup.query.filter_by(patient_id=patient_id).all()    

    test_group = TestGroup.query.get(group_id)    

    if request.method == 'POST':
        for patient_test in test_group.tests:
                result = request.form.get(f'result_{patient_test.id}')
                if result:
                    patient_test.result = result
        
        db.session.commit()
        flash('Results assigned successfully!', "purple")
        # return redirect(url_for('view_test_group',patient_id=patient.id))
    
    return render_template('assign_results.html', patient=patient, test_group=test_group)

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        # new_password = request.form['new_password']


        new_hashed_password = bcrypt.generate_password_hash(request.form['new_password']).decode(
            "utf-8"
        )
        
        current_user.password = new_hashed_password  # Replace with hashed password
        current_user.needs_password_change = False
        
        db.session.commit()
        return redirect(url_for('dashboard'))
    
    return render_template('change_password.html')





@app.route('/dashboard/diagnose/<int:patient_id>/<int:group_id>')
def diagnose(patient_id,group_id):
    patient = Patient.query.get(patient_id)
    
    # test_groups = TestGroup.query.filter_by(patient_id=patient_id).all()
    test_group = TestGroup.query.get(group_id)   
     


    
    return render_template('diagnose.html', patient=patient, test_group=test_group,
                            active_tab="view_patients",)



# @app.route("/dashboard/tt", methods=["GET", "POST"])



@app.route('/dashboard/extra1/<int:patient_id>', methods=["GET", "POST"])
# @requires_roles('manager')
def extra1(patient_id):
    patient = Patient.query.get(patient_id)

    tests = Test.query.filter(or_(Test.name == 'Ferritin', Test.name == 'Fe Serum', Test.name == 'TIBC')).all()
    
    if request.method == 'POST':
        # group_date = request.form['group_name']
        new_group = TestGroup(patient_id=patient.id)
        db.session.add(new_group)
        db.session.commit()

        selected_test_ids = request.form.getlist('test_ids')
        for test_id in selected_test_ids:
            new_patient_test = PatientTest(test_id=test_id, test_group=new_group)
            db.session.add(new_patient_test)

        db.session.commit()
        flash('Test group created successfully!', "purple")    


    return render_template('extra1.html', patient=patient, tests=tests,
                            active_tab="view_patients",)
    

@app.route('/dashboard/extra2/<int:patient_id>', methods=["GET", "POST"])
def extra2(patient_id):
    patient = Patient.query.get(patient_id)

    tests = Test.query.filter(or_(Test.name == 'B9', Test.name == 'B12')).all()
    
    if request.method == 'POST':
        # group_date = request.form['group_name']
        new_group = TestGroup(patient_id=patient.id)
        db.session.add(new_group)
        db.session.commit()

        selected_test_ids = request.form.getlist('test_ids')
        for test_id in selected_test_ids:
            new_patient_test = PatientTest(test_id=test_id, test_group=new_group)
            db.session.add(new_patient_test)

        db.session.commit()
        flash('Test group created successfully!', "purple")    


    return render_template('extra2.html', patient=patient, tests=tests,
                            active_tab="view_patients",)
    




@app.route("/dashboard/view_doctors")
@requires_roles('manager')
def view_doctors():

    users = User.query.filter_by(roles='doctor').all()
    doctors = Doctor.query.all()
    return render_template("view_doctors.html",
                            title = "View doctors", 
                            doctors = doctors,
                            users = users,
                            active_tab="view_doctors",
                            
                            )



@app.route("/dashboard/new_doctor", methods=["GET", "POST"])
@requires_roles('manager')
def new_doctor():
    form = AddUserForm()
    if form.validate_on_submit():
        user = User(
            fname=form.fname.data,
            lname=form.lname.data,
            # username = form.username.data,
            email=form.email.data,
            mobile=form.mobile.data,
            birth_date=form.birth_date.data,
            gender=form.gender.data,

            roles= 'doctor'
        )

        hashed_password = bcrypt.generate_password_hash('dr_'+user.fname + '_' + user.lname).decode(
            "utf-8"
        )
        user.password = hashed_password 
        user_id = User.query.count() +1
        user.username = 'dr_'+user.fname +'_' + str(user_id)
    
        db.session.add(user)
        db.session.commit()

        doctor = Doctor(
            name = user.username,
            user_id = user.id
        )

        db.session.add(doctor)
        db.session.commit()
        flash(f"Doctor: {user.username} has been added successfully", "purple")
        flash(f"Doctor password is dr_{user.fname}_{user.lname}", "purple")

    return render_template("new_doctor.html", title="New doctor", form=form, active_tab="new_doctor",
)




@app.route("/dashboard/doctor/<int:user_id>", methods=["GET", "POST"])
@requires_roles('manager')
def doctor(user_id):
    user_form = UpdateUserForm()
    user = User.query.filter_by(id=user_id).first()
    doctor = Doctor.query.filter_by(user_id=user_id).first()
    user_form.user_id.data = user.id  # Set user ID in the hidden field
    if user_form.validate_on_submit():
        if user_form.picture.data:
            picture_file = save_picture(user_form.picture.data, 'static/user_pics', output_size=(150,150))
            user.image_file = picture_file
        user.username = user_form.username.data
        user.email = user_form.email.data
        user.mobile = user_form.mobile.data
        user.birth_date = user_form.birth_date.data
        user.details = user_form.details.data

        doctor.name = user_form.username.data
        doctor.user_id = user_id

        db.session.commit()
        flash("doctor information updated", "purple")
        return redirect(url_for("doctor",user_id=user.id))
    elif request.method == "GET":
        user_form.username.data = user.username
        user_form.email.data = user.email
        user_form.mobile.data = user.mobile
        user_form.birth_date.data = user.birth_date
        user_form.details.data = user.details

    image_file = url_for('static', filename='user_pics/'+user.image_file)
    return render_template(
        "doctor.html",
        title=user.username,
        user_form=user_form,
        user=user,
        image_file=image_file,
        active_tab="view_doctors",
    )



@app.route("/dashboard/delete_doctor/<int:user_id>", methods=["POST","GET"])
@requires_roles('manager')
def delete_doctor(user_id):
    # test_form = UpdateTestForm()
    doc = Doctor.query.filter_by(user_id=user_id).first()

    user = User.query.filter_by(id=user_id).first()


    if doc and user:
        db.session.delete(doc)
        db.session.delete(user)
        db.session.commit()

        flash(f"Doctor: {doc.name} deleted successfully", "purple")
        return redirect(url_for("view_doctors"))




@app.route("/page1/<int:patient_id>/<int:group_id>/<string:diagnose>")
def page1(patient_id,group_id, diagnose):

    patient = Patient.query.filter_by(id=patient_id).first()
    patient.diagnose = diagnose

    flash(f"تم تأكيد التشخيص ب{patient.diagnose}", "purple")

    return redirect(url_for('diagnose',patient_id= patient.id, group_id = group_id ) )


@app.route("/page2/<int:patient_id>/<int:group_id>/<string:diagnose>")
def page2(patient_id,group_id, diagnose):

    patient = Patient.query.filter_by(id=patient_id).first()
    patient.diagnose = diagnose

    flash(f"تم نفي التشخيص ب{patient.diagnose}", "purple")

    return redirect(url_for('diagnose',patient_id= patient.id, group_id = group_id ) )
