from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from flask_login import current_user
from pythonic.models import User
from wtforms import StringField, PasswordField, SubmitField, BooleanField, DateField,  RadioField, SelectField, TextAreaField, FloatField, IntegerField,HiddenField, SelectMultipleField
from wtforms_sqlalchemy.fields import QuerySelectField
from flask_ckeditor import CKEditorField
from wtforms.validators import (
    DataRequired,
    Length,
    Email,
    Regexp,
    EqualTo,
    ValidationError,
)


import re

# Create a custom validator for mobile numbers
def validate_mobile(form, field):
    mobile_regex = re.compile(r'^\+?1?\d{9,15}$')

    if not mobile_regex.match(field.data):
        raise ValidationError('Invalid mobile number format')


class RegistrationForm(FlaskForm):
    fname = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=25)]
    )
    lname = StringField("Last Name", validators=[DataRequired(), Length(min=2, max=25)])
    # username = StringField(
    #     "Username", validators=[DataRequired(), Length(min=2, max=25)]
    # )
    email = StringField("Email", validators=[DataRequired(), Email()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), validate_mobile])
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[DataRequired()])
    gender = RadioField('Gender', 
                        choices=[('male', 'Male'), ('female', 'Female')],
                        validators=[DataRequired()])

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Regexp(
                "^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&_])[A-Za-z\d@$!%*?&_]{8,32}$"
            ),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Sign Up")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError(
                "Username already exists! Please chosse a different one"
            )

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Email already exists! Please chosse a different one")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
        ],
    )
    remember = BooleanField("Remember Me")
    submit = SubmitField("Log In")


class UpdateProfileForm(FlaskForm):
    # username = StringField(
    #     "Username", validators=[DataRequired(), Length(min=2, max=25)]
    # )
    email = StringField("Email", validators=[DataRequired(), Email()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), validate_mobile])
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[DataRequired()])

    details = TextAreaField("Details")
    picture = FileField(
        "Profile Picture", validators=[FileAllowed(["jpg", "png", "jpeg"])]
    )
    submit = SubmitField("Update")

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError(
                    "Username already exists! Please chosse a different one"
                )

    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError(
                    "Email already exists! Please chosse a different one"
                )



class AddUserForm(FlaskForm):
    fname = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=25)]
    )
    lname = StringField("Last Name", validators=[DataRequired(), Length(min=2, max=25)])
    # username = StringField(
    #     "Username", validators=[DataRequired(), Length(min=2, max=25)]
    # )
    email = StringField("Email", validators=[DataRequired(), Email()])
    mobile = StringField('Mobile Number', validators=[DataRequired(), validate_mobile])
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[DataRequired()])

    # gender = RadioField('Gender', choices=[('male', 'Male'), ('female', 'Female')], validators=[DataRequired()])

    gender = RadioField('Gender', 
                        choices=[('male', 'Male'), ('female', 'Female')],
                        validators=[DataRequired()])
    # gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female')],
                        #   validators=[DataRequired()])

    # gender = SelectField('Gender', 
    #                      choices=[('', 'Select Gender'), ('male', 'Male'), ('female', 'Female')], 
    #                      validators=[DataRequired()])

    password = HiddenField()
    submit = SubmitField("Add")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError(
                "Username already exists! Please chosse a different one"
            )

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("Email already exists! Please chosse a different one")
      



def unique_username(UpdateUserForm, field):
    # Check if the username already exists for another patient
    existing_user = User.query.filter(User.username == field.data, User.id != UpdateUserForm.user_id.data).first()
    if existing_user:
        raise ValidationError('This username is already taken. Please choose another one.')

def unique_email(UpdateUserForm, field):
    # Check if the username already exists for another patient
    existing_user = User.query.filter(User.email == field.data, User.id != UpdateUserForm.user_id.data).first()
    if existing_user:
        raise ValidationError('This email is already taken. Please choose another one.')
    


class UpdateUserForm(FlaskForm):
    user_id = HiddenField()
    username = StringField(
        "Username", validators=[DataRequired(), Length(min=2, max=25),unique_username]
    )
    email = StringField("Email", validators=[DataRequired(), Email(), unique_email])
    mobile = StringField('Mobile Number', validators=[DataRequired(), validate_mobile])
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[DataRequired()])

    details = TextAreaField("Details")
    picture = FileField(
        "Profile Picture", validators=[FileAllowed(["jpg", "png","jpeg"])]
    )

    submit = SubmitField("Update")



class TestForm(FlaskForm):
    name = StringField('Test Name', validators=[DataRequired()])
    description = StringField('Description')
    low = FloatField('Low value')
    high = FloatField('High Value')
    submit = SubmitField('Add Test')


class UpdateTestForm(FlaskForm):
    test_id = HiddenField()
    name = StringField('Test Name', validators=[DataRequired()])
    description = StringField('Description')
    low = FloatField('Low value')
    high = FloatField('High Value')
    submit = SubmitField('Update Test')
