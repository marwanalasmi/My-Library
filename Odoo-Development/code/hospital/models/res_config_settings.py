from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    hospital_send_reminders = fields.Boolean(
        string="Appointment Reminders",
        config_parameter="hospital.send_reminders",
        help="Email patients the day before their confirmed appointments.",
    )
