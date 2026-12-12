from datetime import timedelta

from odoo import fields, models


class HospitalAppointment(models.Model):
    _inherit = "hospital.appointment"

    def _portal_can_cancel(self):
        self.ensure_one()
        limit = fields.Datetime.now() + timedelta(hours=24)
        return self.state in ("draft", "confirmed") and self.start > limit
