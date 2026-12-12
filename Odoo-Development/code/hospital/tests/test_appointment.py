from datetime import datetime, timedelta

from psycopg2 import IntegrityError

from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged
from odoo.tools import mute_logger

from .common import HospitalTestCommon


@tagged("hospital")
class TestAppointment(HospitalTestCommon):

    def test_reference_is_generated(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        self.assertTrue(appointment.name.startswith("APT/"))

    def test_patient_gets_contact(self):
        self.assertTrue(self.patient.partner_id)
        self.assertEqual(self.patient.partner_id.name, "Test Patient")

    def test_overlap_is_rejected(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        with self.assertRaises(ValidationError):
            self._create_appointment(datetime(2030, 1, 1, 9, 15))

    def test_adjacent_is_allowed(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        adjacent = self._create_appointment(datetime(2030, 1, 1, 9, 30))
        self.assertTrue(adjacent)

    def test_other_doctor_same_time_is_allowed(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)
        self.assertTrue(other)

    def test_cancelled_does_not_block(self):
        first = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        first.action_cancel()
        second = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        with self.assertRaises(ValidationError):
            first.action_draft()
        self.assertEqual(second.state, "draft")

    def test_workflow(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        appointment.action_confirm()
        appointment.action_done()
        self.assertEqual(appointment.state, "done")
        with self.assertRaises(UserError):
            appointment.action_confirm()
        with self.assertRaises(UserError):
            appointment.unlink()

    def test_end_and_age(self):
        self.patient.birth_date = "1990-01-01"
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        self.assertEqual(appointment.end, datetime(2030, 1, 1, 9, 30))
        self.assertGreater(appointment.patient_age, 30)
        seniors = self.env["hospital.patient"].search([("age", ">=", 100)])
        self.assertNotIn(self.patient, seniors)

    def test_duration_follows_doctor(self):
        self.doctor.appointment_duration = 0.25
        with Form(self.env["hospital.appointment"]) as form:
            form.patient_id = self.patient
            form.doctor_id = self.doctor
            self.assertEqual(form.duration, 0.25)
            form.start = datetime(2030, 1, 1, 9, 0)
        appointment = form.save()
        self.assertEqual(appointment.end, datetime(2030, 1, 1, 9, 15))

    def test_reschedule_wizard(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        wizard = self.env["hospital.appointment.reschedule"].with_context(
            active_ids=appointment.ids,
        ).create({"shift_days": 2})
        wizard.action_apply()
        self.assertEqual(appointment.start, datetime(2030, 1, 3, 9, 0))

    def test_book_for_national_id(self):
        reference = self.env["hospital.appointment"].book_for_national_id(
            "T-001", self.doctor.id, "2030-01-02 09:00:00",
        )
        appointment = self.env["hospital.appointment"].search([("name", "=", reference)])
        self.assertEqual(appointment.state, "confirmed")

    def test_prescription_report_renders(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "hospital.action_report_prescription", appointment.ids,
        )
        self.assertIn(b"Test Patient", html)

    def test_national_id_is_unique(self):
        with self.assertRaises(IntegrityError), mute_logger("odoo.sql_db"):
            self.env["hospital.patient"].create({"name": "Duplicate", "national_id": "T-001"})

    def test_reminders_follow_setting(self):
        appointment = self._create_appointment(fields.Datetime.now() + timedelta(days=1))
        appointment.action_confirm()
        Params = self.env["ir.config_parameter"].sudo()
        Params.set_bool("hospital.send_reminders", False)
        self.env["hospital.appointment"]._cron_send_reminders()
        self.assertFalse(appointment.reminder_sent)
        self.env["res.config.settings"].create({"hospital_send_reminders": True}).execute()
        self.assertTrue(Params.get_bool("hospital.send_reminders"))
