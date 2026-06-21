from core.orm.models import BaseModelORM, model
from core.orm.fields import CharField, IntegerField

@model('hr.employee')
class Employee(BaseModelORM):
    _table = 'hr_employee'

    name = CharField(string="Nombre", required=True)
    job_title = CharField(string="Cargo")
    age = IntegerField(string="Edad")
