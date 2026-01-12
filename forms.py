from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import StringField, PasswordField, FileField, FloatField
from wtforms.fields import RadioField, SelectField, DateField, SubmitField
from wtforms.validators import DataRequired, length, equal_to


class RegisterForm(FlaskForm):
    username = StringField("შეიყვანე იუზერნეიმი", validators=[DataRequired()])
    password = PasswordField("შეიყვანე პაროლი", validators=[DataRequired(), length(min=8, max=64)])
    repeat_password = PasswordField("გაიმეორე პაროლი", validators=[DataRequired(), equal_to("password")])


    submit = SubmitField("რეგისტრაცია")


class LoginForm(FlaskForm):
    username = StringField("შეიყვანე იუზერნეიმი")
    password = PasswordField("შეიყვანე პაროლი")

    login = SubmitField("შესვლა")



class ProductForm(FlaskForm):
    name = StringField("შეიყვანე პროდუქტის სახელი")
    price = FloatField("შეიყვანე პროდუქტის ფასი")
    img = FileField("აირჩიეთ პროდუქტის ფოტო",
                            validators=[FileAllowed(["png", "jpeg", "jpg"])])

    submit = SubmitField("შექმნა")


class AskForm(FlaskForm):
    question = StringField("Ask AI", validators=[DataRequired(), length(max=200, message="Maximum 200 characters allowed.")])

    submit = SubmitField("Send")
