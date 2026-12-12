from datetime import datetime, timedelta

from odoo.fields import Command
from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install", "hospital")
class TestPortal(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.doctor = cls.env["hospital.doctor"].create({"name": "Dr. Portal"})
        cls.patient = cls.env["hospital.patient"].create({"name": "Portal Patient"})
        cls.other_patient = cls.env["hospital.patient"].create({"name": "Other Patient"})
        cls.portal_user = cls.env["res.users"].create({
            "name": "Portal Patient",
            "login": "portal_patient",
            "password": "portal_patient",
            "partner_id": cls.patient.partner_id.id,
            "group_ids": [Command.set([cls.env.ref("base.group_portal").id])],
        })
        start = datetime.now() + timedelta(days=3)
        cls.own = cls.env["hospital.appointment"].create({
            "patient_id": cls.patient.id, "doctor_id": cls.doctor.id, "start": start,
        })
        cls.other = cls.env["hospital.appointment"].create({
            "patient_id": cls.other_patient.id, "doctor_id": cls.doctor.id,
            "start": start + timedelta(hours=2),
        })

    def test_list_shows_only_own_appointments(self):
        self.authenticate("portal_patient", "portal_patient")
        response = self.url_open("/my/appointments")
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.own.name, response.text)
        self.assertNotIn(self.other.name, response.text)

    def test_other_patient_appointment_redirects(self):
        self.authenticate("portal_patient", "portal_patient")
        response = self.url_open(f"/my/appointments/{self.other.id}", allow_redirects=False)
        self.assertIn(response.status_code, (302, 303))

    def test_portal_cancel_rule(self):
        self.assertTrue(self.own._portal_can_cancel())
        soon = self.env["hospital.appointment"].create({
            "patient_id": self.patient.id, "doctor_id": self.doctor.id,
            "start": datetime.now() + timedelta(hours=1),
        })
        self.assertFalse(soon._portal_can_cancel())

    def test_prescription_download(self):
        self.authenticate("portal_patient", "portal_patient")
        url = f"/my/appointments/{self.own.id}/prescription"
        response = self.url_open(url, allow_redirects=False)
        self.assertIn(response.status_code, (302, 303), "not done yet: redirect to the detail page")
        self.own.sudo().write({"state": "done"})
        response = self.url_open(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.own.name, response.headers["Content-Disposition"])
        response = self.url_open(f"/my/appointments/{self.other.id}/prescription", allow_redirects=False)
        self.assertIn(response.status_code, (302, 303))
