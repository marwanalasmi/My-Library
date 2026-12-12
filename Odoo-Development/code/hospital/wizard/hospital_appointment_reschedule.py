from datetime import timedelta

from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import UserError


class HospitalAppointmentReschedule(models.TransientModel):
    _name = "hospital.appointment.reschedule"
    _description = "Reschedule Appointments"

    appointment_ids = fields.Many2many(
        "hospital.appointment",
        string="Appointments",
        default=lambda self: self.env.context.get("active_ids"),
    )
    new_doctor_id = fields.Many2one("hospital.doctor", string="New Doctor")
    shift_days = fields.Integer(string="Postpone by (days)")
    appointment_count = fields.Integer(compute="_compute_appointment_count")

    @api.depends("appointment_ids")
    def _compute_appointment_count(self):
        for wizard in self:
            wizard.appointment_count = len(wizard.appointment_ids)

    def action_apply(self):
        self.ensure_one()
        if not self.new_doctor_id and not self.shift_days:
            raise UserError(self.env._("Choose a new doctor or a number of days to postpone."))
        appointments = self.appointment_ids
        if not appointments:
            raise UserError(self.env._("No appointment selected."))
        if any(appointment.state not in ("draft", "confirmed") for appointment in appointments):
            raise UserError(self.env._("Only draft or confirmed appointments can be rescheduled."))

        for appointment in appointments:
            vals = {}
            if self.new_doctor_id:
                vals["doctor_id"] = self.new_doctor_id.id
            if self.shift_days:
                vals["start"] = appointment.start + timedelta(days=self.shift_days)
            appointment.write(vals)
            appointment.message_post(
                body=Markup("Rescheduled through the reschedule wizard by %s.") % self.env.user.name,
                subtype_xmlid="mail.mt_note",
            )

        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Rescheduled Appointments"),
            "res_model": "hospital.appointment",
            "view_mode": "list,form",
            "domain": [("id", "in", appointments.ids)],
        }
