from odoo import api, models


class ReportPrescription(models.AbstractModel):
    _name = "report.hospital.report_prescription"
    _description = "Prescription Report"

    @api.model
    def _get_report_values(self, docids, data=None):
        appointments = self.env["hospital.appointment"].browse(docids)
        return {
            "doc_ids": docids,
            "doc_model": "hospital.appointment",
            "docs": appointments,
            "visit_counts": appointments.patient_id._get_visit_counts(),
        }
