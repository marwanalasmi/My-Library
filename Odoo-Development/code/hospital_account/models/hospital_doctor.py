from odoo import fields, models


class HospitalDoctor(models.Model):
    _inherit = "hospital.doctor"

    consultation_product_id = fields.Many2one(
        "product.product",
        string="Consultation Product",
        domain="[('type', '=', 'service')]",
        help="Service used to invoice this doctor's appointments.",
    )
