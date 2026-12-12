from datetime import datetime

from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import HospitalTestCommon


@tagged("hospital", "hospital_access")
class TestAccess(HospitalTestCommon):

    def test_doctor_sees_only_own_appointments(self):
        own = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.doctor)
        other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)

        visible = self.env["hospital.appointment"].with_user(self.doctor_user).search([])
        self.assertIn(own, visible)
        self.assertNotIn(other, visible)
        with self.assertRaises(AccessError):
            other.with_user(self.doctor_user).read(["name"])

    def test_doctor_cannot_create_patient(self):
        with self.assertRaises(AccessError):
            self.env["hospital.patient"].with_user(self.doctor_user).create({"name": "X"})

    def test_receptionist_creates_patient_and_appointment(self):
        Patient = self.env["hospital.patient"].with_user(self.receptionist)
        patient = Patient.create({"name": "Front Desk Patient"})
        self.assertTrue(patient.partner_id)
        appointment = self.env["hospital.appointment"].with_user(self.receptionist).create({
            "patient_id": patient.id, "doctor_id": self.doctor.id, "start": datetime(2030, 1, 5, 9, 0),
        })
        self.assertEqual(appointment.state, "draft")

    def test_receptionist_cannot_delete_patient(self):
        with self.assertRaises(AccessError):
            self.patient.with_user(self.receptionist).unlink()

    def test_receptionist_cannot_read_doctor_note(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        with self.assertRaises(AccessError):
            appointment.with_user(self.receptionist).read(["doctor_note"])

    def test_doctor_writes_prescription_on_own_appointment_only(self):
        own = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.doctor)
        other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)
        Line = self.env["hospital.prescription.line"].with_user(self.doctor_user)
        Line.create({"appointment_id": own.id, "medicine": "Paracetamol"})
        with self.assertRaises(AccessError):
            Line.create({"appointment_id": other.id, "medicine": "Paracetamol"})

    def test_receptionist_prints_prescription_without_notes(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        appointment.doctor_note = "Internal note"
        Report = self.env["ir.actions.report"].with_user(self.receptionist)
        html, _ = Report._render_qweb_html("hospital.action_report_prescription", appointment.ids)
        self.assertNotIn(b"Internal note", html)
