from datetime import timedelta
from unittest.mock import patch

from odoo import fields

from .common import HospitalTestCommon


class TestReminders(HospitalTestCommon):

    def test_reminder_is_sent_once(self):
        # Outside a running cron, _commit_progress calls cr.commit(),
        # which TransactionCase forbids: replace it for this test.
        self.startPatcher(patch.object(
            self.env.registry["ir.cron"], "_commit_progress", return_value=float("inf"),
        ))
        self.patient.email = "patient@example.com"
        tomorrow = fields.Datetime.now().replace(hour=9, minute=0, second=0) + timedelta(days=1)
        appointment = self.env["hospital.appointment"].create({
            "patient_id": self.patient.id,
            "doctor_id": self.doctor.id,
            "start": tomorrow,
        })
        appointment.action_confirm()

        Appointment = self.env["hospital.appointment"]
        Appointment._cron_send_reminders()
        self.assertTrue(appointment.reminder_sent)

        mails_before = self.env["mail.mail"].search_count([("model", "=", "hospital.appointment")])
        Appointment._cron_send_reminders()
        mails_after = self.env["mail.mail"].search_count([("model", "=", "hospital.appointment")])
        self.assertEqual(mails_before, mails_after)
