from odoo import fields, models


class HospitalSpecialty(models.Model):
    _name = "hospital.specialty"
    _description = "Medical Specialty"
    _order = "name"

    name = fields.Char(required=True, translate=True)
    doctor_ids = fields.Many2many(
        "hospital.doctor",
        "hospital_doctor_hospital_specialty_rel",
        "hospital_specialty_id",
        "hospital_doctor_id",
        string="Doctors",
    )
    active = fields.Boolean(default=True)
