from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    patient_ids = fields.One2many("hospital.patient", "partner_id", string="Patients")
    patient_count = fields.Integer(compute="_compute_patient_count")

    @api.depends("patient_ids")
    def _compute_patient_count(self):
        counts = dict(self.env["hospital.patient"]._read_group(
            [("partner_id", "in", self.ids)], ["partner_id"], ["__count"],
        ))
        for partner in self:
            partner.patient_count = counts.get(partner, 0)

    def action_view_patients(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Patients"),
            "res_model": "hospital.patient",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {"default_partner_id": self.id, "default_name": self.name},
        }
