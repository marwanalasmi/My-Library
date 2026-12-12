from datetime import datetime

from odoo.exceptions import UserError
from odoo.tests import tagged

from odoo.addons.hospital.tests.common import HospitalTestCommon


@tagged("post_install", "-at_install", "hospital")
class TestInvoice(HospitalTestCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env["product.product"].create({
            "name": "Consultation", "type": "service", "list_price": 200.0,
        })
        cls.doctor.consultation_product_id = cls.product

    def _done_appointment(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        appointment.action_confirm()
        appointment.action_done()
        return appointment

    def test_invoice_from_done_appointment(self):
        appointment = self._done_appointment()
        appointment.action_create_invoice()
        invoice = appointment.invoice_id
        self.assertEqual(invoice.move_type, "out_invoice")
        self.assertEqual(invoice.state, "draft")
        self.assertEqual(invoice.partner_id, self.patient.partner_id)
        self.assertEqual(invoice.invoice_line_ids.product_id, self.product)
        self.assertEqual(appointment.payment_state, invoice.payment_state)

    def test_cannot_invoice_twice_or_before_done(self):
        draft = self._create_appointment(datetime(2030, 1, 2, 9, 0))
        with self.assertRaises(UserError):
            draft.action_create_invoice()
        appointment = self._done_appointment()
        appointment.action_create_invoice()
        with self.assertRaises(UserError):
            appointment.action_create_invoice()

    def test_receptionist_can_invoice(self):
        appointment = self._done_appointment()
        appointment.with_user(self.receptionist).action_create_invoice()
        self.assertTrue(appointment.invoice_id)
