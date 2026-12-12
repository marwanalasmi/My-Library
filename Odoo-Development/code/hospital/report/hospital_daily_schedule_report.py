from collections import defaultdict

from odoo import api, fields, models


class ReportDailySchedule(models.AbstractModel):
    _name = "report.hospital.report_daily_schedule"
    _description = "Doctor Daily Schedule"

    @api.model
    def _get_report_values(self, docids, data=None):
        doctors = self.env["hospital.doctor"].browse(docids)
        appointments = self.env["hospital.appointment"].search([
            ("doctor_id", "in", doctors.ids),
            ("state", "!=", "cancelled"),
            ("start", ">=", "today"),
            ("start", "<", "today +1d"),
        ], order="start")

        by_doctor = defaultdict(lambda: self.env["hospital.appointment"])
        for appointment in appointments:
            by_doctor[appointment.doctor_id] |= appointment

        return {
            "doc_ids": docids,
            "doc_model": "hospital.doctor",
            "docs": doctors,
            "appointments_by_doctor": by_doctor,
            "today": fields.Date.context_today(self),
        }
