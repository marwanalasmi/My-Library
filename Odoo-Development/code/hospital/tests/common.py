from odoo.tests import TransactionCase, new_test_user


class HospitalTestCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.receptionist = new_test_user(cls.env, login="test_reception",
                                         groups="hospital.group_hospital_receptionist")
        cls.doctor_user = new_test_user(cls.env, login="test_doctor",
                                        groups="hospital.group_hospital_doctor")
        cls.doctor = cls.env["hospital.doctor"].create({
            "name": "Dr. Test", "user_id": cls.doctor_user.id, "appointment_duration": 0.5,
        })
        cls.other_doctor = cls.env["hospital.doctor"].create({"name": "Dr. Other"})
        cls.patient = cls.env["hospital.patient"].create({"name": "Test Patient", "national_id": "T-001"})

    def _create_appointment(self, start, doctor=None, patient=None):
        return self.env["hospital.appointment"].create({
            "patient_id": (patient or self.patient).id,
            "doctor_id": (doctor or self.doctor).id,
            "start": start,
        })
