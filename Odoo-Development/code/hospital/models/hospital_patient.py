from datetime import datetime, time, timedelta

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    _description = "Patient"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, index="trigram", tracking=True)
    national_id = fields.Char(string="National ID", index=True, copy=False, tracking=True)
    birth_date = fields.Date()
    gender = fields.Selection([
        ("male", "Male"),
        ("female", "Female"),
    ])
    blood_type = fields.Selection([
        ("a+", "A+"), ("a-", "A-"),
        ("b+", "B+"), ("b-", "B-"),
        ("ab+", "AB+"), ("ab-", "AB-"),
        ("o+", "O+"), ("o-", "O-"),
    ])
    registration_date = fields.Date(default=fields.Date.context_today, readonly=True)
    note = fields.Text()
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    partner_id = fields.Many2one("res.partner", string="Contact", ondelete="restrict")
    phone = fields.Char(related="partner_id.phone", readonly=False)
    email = fields.Char(related="partner_id.email", readonly=False)
    appointment_ids = fields.One2many("hospital.appointment", "patient_id", string="Appointments")

    age = fields.Integer(compute="_compute_age", search="_search_age")
    appointment_count = fields.Integer(compute="_compute_appointment_count")

    _national_id_unique = models.Constraint(
        "UNIQUE(national_id)",
        "A patient with this National ID already exists.",
    )

    # ------------------------------------------------------------
    # Compute
    # ------------------------------------------------------------

    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for patient in self:
            patient.age = relativedelta(today, patient.birth_date).years if patient.birth_date else 0

    def _search_age(self, operator, value):
        if operator == "<=":
            operator, value = "<", value + 1
        elif operator == ">":
            operator, value = ">=", value + 1
        if operator not in ("<", ">="):
            return NotImplemented
        boundary = fields.Date.context_today(self) - relativedelta(years=value)
        # age < N  <=>  born after (today - N years)
        return [("birth_date", ">" if operator == "<" else "<=", boundary)]

    @api.depends("appointment_ids")
    def _compute_appointment_count(self):
        counts = dict(self.env["hospital.appointment"]._read_group(
            [("patient_id", "in", self.ids)], ["patient_id"], ["__count"],
        ))
        for patient in self:
            patient.appointment_count = counts.get(patient, 0)

    # ------------------------------------------------------------
    # Constraints
    # ------------------------------------------------------------

    @api.constrains("birth_date")
    def _check_birth_date(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.birth_date and patient.birth_date > today:
                raise ValidationError(self.env._("The birth date cannot be in the future."))

    # ------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("partner_id"):
                partner = self.env["res.partner"].create({"name": vals.get("name")})
                vals["partner_id"] = partner.id
        return super().create(vals_list)

    # ------------------------------------------------------------
    # Actions and helpers
    # ------------------------------------------------------------

    def action_view_appointments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Appointments"),
            "res_model": "hospital.appointment",
            "view_mode": "list,form",
            "domain": [("patient_id", "=", self.id)],
            "context": {"default_patient_id": self.id},
        }

    def _get_visit_counts(self):
        """Return {patient: number of done appointments} in one query."""
        groups = self.env["hospital.appointment"]._read_group(
            [("patient_id", "in", self.ids), ("state", "=", "done")],
            ["patient_id"],
            ["__count"],
        )
        return dict(groups)

    def _populate_appointments(self, per_patient=5):
        """Create non-overlapping appointments for these patients (performance tests).

        Called by the ``fake_hospital_full`` populate blueprint. Each appointment takes
        the next half-hour slot of the next doctor, computed from the patient id, so
        separate batches never collide.
        """
        doctors = self.env["hospital.doctor"].search([], order="id")
        base = datetime.combine(fields.Date.today() + timedelta(days=1), time(6, 0))
        vals_list = []
        for patient in self:
            for k in range(per_patient):
                slot = patient.id * per_patient + k
                vals_list.append({
                    "patient_id": patient.id,
                    "doctor_id": doctors[slot % len(doctors)].id,
                    "start": base + timedelta(minutes=30 * (slot // len(doctors))),
                    "duration": 0.5,
                })
        return self.env["hospital.appointment"].create(vals_list)
