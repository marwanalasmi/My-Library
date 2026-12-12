from odoo import fields, models
from odoo.exceptions import UserError
from odoo.fields import Command


class HospitalAppointment(models.Model):
    _inherit = "hospital.appointment"

    invoice_id = fields.Many2one("account.move", string="Invoice", readonly=True, copy=False)
    payment_state = fields.Selection(related="invoice_id.payment_state", string="Payment Status")

    def action_create_invoice(self):
        for appointment in self:
            if appointment.state != "done":
                raise UserError(self.env._("Only completed appointments can be invoiced."))
            if appointment.invoice_id:
                raise UserError(self.env._("%s is already invoiced.", appointment.name))
            if not appointment.doctor_id.consultation_product_id:
                raise UserError(self.env._(
                    "Set a consultation product on %s before invoicing.", appointment.doctor_id.name,
                ))

        invoices = self.env["account.move"].create([
            appointment._prepare_invoice_values() for appointment in self
        ])
        for appointment, invoice in zip(self, invoices):
            appointment.invoice_id = invoice
        return self._action_view_invoices(invoices)

    def _prepare_invoice_values(self):
        self.ensure_one()
        return {
            "move_type": "out_invoice",
            "partner_id": self.patient_id.partner_id.id,
            "invoice_date": fields.Date.context_today(self),
            "invoice_origin": self.name,
            "invoice_line_ids": [
                Command.create({
                    "product_id": self.doctor_id.consultation_product_id.id,
                    "quantity": 1,
                }),
            ],
        }

    def action_view_invoice(self):
        self.ensure_one()
        return self._action_view_invoices(self.invoice_id)

    def _action_view_invoices(self, invoices):
        action = {
            "type": "ir.actions.act_window",
            "res_model": "account.move",
            "name": self.env._("Invoices"),
        }
        if len(invoices) == 1:
            action.update({"view_mode": "form", "res_id": invoices.id})
        else:
            action.update({"view_mode": "list,form", "domain": [("id", "in", invoices.ids)]})
        return action
