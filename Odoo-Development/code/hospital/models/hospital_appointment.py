import logging
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.fields import Domain

_logger = logging.getLogger(__name__)


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    _description = "Appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start desc"
    _check_company_auto = True

    @api.model
    def _default_doctor_id(self):
        return self.env["hospital.doctor"].search([("user_id", "=", self.env.uid)], limit=1)

    name = fields.Char(string="Reference", required=True, copy=False, default="New")
    company_id = fields.Many2one(
        "res.company", required=True, index=True,
        default=lambda self: self.env.company,
    )
    patient_id = fields.Many2one(
        "hospital.patient", required=True, ondelete="restrict", index=True,
        check_company=True,
    )
    doctor_id = fields.Many2one(
        "hospital.doctor", required=True, ondelete="restrict", index=True,
        check_company=True, tracking=True, default=_default_doctor_id,
    )
    start = fields.Datetime(required=True, default=fields.Datetime.now, tracking=True)
    duration = fields.Float(
        string="Duration (hours)",
        compute="_compute_duration", store=True, readonly=False, precompute=True,
    )
    end = fields.Datetime(compute="_compute_end", store=True, index=True)
    state = fields.Selection([
        ("draft", "Draft"),
        ("confirmed", "Confirmed"),
        ("done", "Done"),
        ("cancelled", "Cancelled"),
    ], default="draft", required=True, tracking=True)
    priority = fields.Selection([("0", "Normal"), ("1", "Urgent")], default="0")
    patient_age = fields.Integer(related="patient_id.age")
    doctor_note = fields.Text(groups="hospital.group_hospital_doctor")
    prescription_line_ids = fields.One2many(
        "hospital.prescription.line", "appointment_id", string="Prescription",
    )
    reminder_sent = fields.Boolean(copy=False, readonly=True)

    _duration_positive = models.Constraint(
        "CHECK(duration > 0)",
        "The appointment duration must be positive.",
    )
    _doctor_start_idx = models.Index("(doctor_id, start)")

    # ------------------------------------------------------------
    # Compute and onchange
    # ------------------------------------------------------------

    @api.depends("doctor_id")
    def _compute_duration(self):
        for appointment in self:
            appointment.duration = appointment.doctor_id.appointment_duration or 0.5

    @api.depends("start", "duration")
    def _compute_end(self):
        for appointment in self:
            if appointment.start:
                appointment.end = appointment.start + timedelta(hours=appointment.duration)
            else:
                appointment.end = False

    @api.onchange("patient_id", "start")
    def _onchange_patient_same_day(self):
        if not (self.patient_id and self.start):
            return None
        day_start = self.start.replace(hour=0, minute=0, second=0)
        same_day = self.env["hospital.appointment"].search_count([
            ("patient_id", "=", self.patient_id.id),
            ("id", "!=", self._origin.id),
            ("state", "in", ["draft", "confirmed"]),
            ("start", ">=", day_start),
            ("start", "<", day_start + timedelta(days=1)),
        ])
        if same_day:
            return {
                "warning": {
                    "title": self.env._("Existing appointment"),
                    "message": self.env._("This patient already has an open appointment on the same day."),
                    "type": "notification",
                },
            }
        return None

    # ------------------------------------------------------------
    # Constraints
    # ------------------------------------------------------------

    @api.constrains("doctor_id", "start", "duration", "state")
    def _check_doctor_availability(self):
        for appointment in self:
            if appointment.state == "cancelled":
                continue
            overlap = Domain.AND([
                Domain("id", "!=", appointment.id),
                Domain("doctor_id", "=", appointment.doctor_id.id),
                Domain("state", "!=", "cancelled"),
                Domain("start", "<", appointment.end),
                Domain("end", ">", appointment.start),
            ])
            if self.sudo().search_count(overlap, limit=1):
                raise ValidationError(self.env._(
                    "%(doctor)s already has an appointment overlapping %(start)s.",
                    doctor=appointment.doctor_id.name,
                    start=appointment._get_local_start_display(),
                ))

    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(appointment.state == "done" for appointment in self):
            raise UserError(self.env._("Completed appointments cannot be deleted."))

    # ------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("hospital.appointment") or "New"
        return super().create(vals_list)

    # ------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------

    def action_confirm(self):
        if any(appointment.state != "draft" for appointment in self):
            raise UserError(self.env._("Only draft appointments can be confirmed."))
        self.write({"state": "confirmed"})
        template = self.env.ref("hospital.mail_template_appointment_confirmed")
        for appointment in self:
            if appointment.patient_id.email:
                template.send_mail(appointment.id)

    def action_done(self):
        if any(appointment.state != "confirmed" for appointment in self):
            raise UserError(self.env._("Only confirmed appointments can be marked as done."))
        self.write({"state": "done"})
        for appointment in self.filtered("prescription_line_ids"):
            appointment.activity_schedule(
                "mail.mail_activity_data_todo",
                date_deadline=fields.Date.context_today(self) + timedelta(days=7),
                summary=self.env._("Follow-up on prescription"),
                user_id=appointment.doctor_id.user_id.id or self.env.uid,
            )

    def action_cancel(self):
        if any(appointment.state not in ("draft", "confirmed") for appointment in self):
            raise UserError(self.env._("Only draft or confirmed appointments can be cancelled."))
        self.write({"state": "cancelled"})

    def action_draft(self):
        if any(appointment.state != "cancelled" for appointment in self):
            raise UserError(self.env._("Only cancelled appointments can be reset to draft."))
        self.write({"state": "draft"})

    # ------------------------------------------------------------
    # Integration and dashboard
    # ------------------------------------------------------------

    @api.model
    def book_for_national_id(self, national_id, doctor_id, start):
        """Book and confirm an appointment for an existing patient.

        Intended for external integrations: runs in a single transaction.
        ``start`` is expected in UTC. Returns the reference of the appointment.
        """
        patient = self.env["hospital.patient"].search([("national_id", "=", national_id)], limit=1)
        if not patient:
            raise UserError(self.env._("No patient with National ID %s.", national_id))
        appointment = self.create({
            "patient_id": patient.id,
            "doctor_id": doctor_id,
            "start": start,
        })
        appointment.action_confirm()
        return appointment.name

    @api.model
    @api.readonly
    def get_dashboard_data(self):
        today = [("start", ">=", "today"), ("start", "<", "today +1d")]
        by_state = self._read_group(today, ["state"], ["__count"])
        by_doctor = self._read_group(today + [("state", "!=", "cancelled")], ["doctor_id"], ["__count"])
        state_labels = dict(self._fields["state"]._description_selection(self.env))
        return {
            "states": [{"label": state_labels[state], "count": count} for state, count in by_state],
            "doctors": [{"name": doctor.name, "count": count} for doctor, count in by_doctor],
        }

    # ------------------------------------------------------------
    # Crons
    # ------------------------------------------------------------

    @api.model
    def _cron_send_reminders(self, batch_size=100):
        if not self.env["ir.config_parameter"].sudo().get_bool("hospital.send_reminders"):
            return
        domain = [
            ("state", "=", "confirmed"),
            ("reminder_sent", "=", False),
            ("start", ">=", "today +1d"),
            ("start", "<", "today +2d"),
        ]
        appointments = self.search(domain, limit=batch_size)
        remaining = len(appointments) if len(appointments) < batch_size else self.search_count(domain)
        self.env["ir.cron"]._commit_progress(remaining=remaining)

        template = self.env.ref("hospital.mail_template_appointment_reminder")
        for appointment in appointments:
            if appointment.patient_id.email:
                template.send_mail(appointment.id)
            appointment.reminder_sent = True
            self.env["ir.cron"]._commit_progress(1)
        _logger.info("Appointment reminders: %d sent, %d remaining",
                     len(appointments), remaining - len(appointments))

    @api.model
    def _cron_cancel_expired_drafts(self, batch_size=200):
        domain = [("state", "=", "draft"), ("end", "<", "now")]
        appointments = self.search(domain, limit=batch_size)
        remaining = len(appointments) if len(appointments) < batch_size else self.search_count(domain)
        self.env["ir.cron"]._commit_progress(remaining=remaining)

        appointments.action_cancel()
        for appointment in appointments:
            appointment.message_post(
                body=self.env._("Cancelled automatically: the appointment time passed while it was still a draft."),
                subtype_xmlid="mail.mt_note",
            )
        self.env["ir.cron"]._commit_progress(len(appointments))

    # ------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------

    def _get_local_start_display(self):
        self.ensure_one()
        tz = self.patient_id.partner_id.tz or self.env.context.get("tz") or self.env.user.tz
        local_start = fields.Datetime.context_timestamp(self.with_context(tz=tz), self.start)
        return local_start.strftime("%Y-%m-%d %H:%M")


class HospitalPrescriptionLine(models.Model):
    _name = "hospital.prescription.line"
    _description = "Prescription Line"
    _rec_name = "medicine"

    appointment_id = fields.Many2one("hospital.appointment", required=True, ondelete="cascade", index=True)
    medicine = fields.Char(required=True)
    dosage = fields.Char()
    duration_days = fields.Integer(string="Duration (days)")
