from flask_wtf import FlaskForm
from wtforms import SelectField, SubmitField

from .models import DEPARTMENTS


class DepartmentForm(FlaskForm):
    department = SelectField("Select Department", choices=[(d, d) for d in DEPARTMENTS])
    submit = SubmitField("Go")
