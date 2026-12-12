from datetime import datetime, time, timedelta

from odoo import fields, models
from odoo.fields import Domain


class HospitalDoctor(models.Model):
    _name = "hospital.doctor"
    _description = "Doctor"
    _order = "name"

    name = fields.Char(required=True)
    user_id = fields.Many2one("res.users", string="Related User", ondelete="set null")
    specialty_ids = fields.Many2many(
        "hospital.specialty",
        "hospital_doctor_hospital_specialty_rel",
        "hospital_doctor_id",
        "hospital_specialty_id",
        string="Specialties",
    )
    appointment_ids = fields.One2many("hospital.appointment", "doctor_id", string="Appointments")
    appointment_duration = fields.Float(string="Default Duration (hours)", default=0.5)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    def _get_appointments_for_day(self, day):
        """Return the active appointments of these doctors on the given date (UTC bounds)."""
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        return self.env["hospital.appointment"].search([
            ("doctor_id", "in", self.ids),
            ("start", ">=", start),
            ("start", "<", end),
            ("state", "!=", "cancelled"),
        ], order="start")

    def _get_open_appointments(self, date_from=None, date_to=None):
        """Draft or confirmed appointments of these doctors, optionally within a period."""
        domain = Domain("doctor_id", "in", self.ids) & Domain("state", "in", ["draft", "confirmed"])
        if date_from:
            domain &= Domain("start", ">=", date_from)
        if date_to:
            domain &= Domain("start", "<", date_to)
        return self.env["hospital.appointment"].search(domain, order="start")
