from datetime import datetime

from odoo import http
from odoo.exceptions import AccessError, MissingError, ValidationError
from odoo.fields import Domain
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal


class HospitalPortal(CustomerPortal):

    def _appointments_domain(self):
        return Domain("patient_id.partner_id", "=", request.env.user.partner_id.id)

    def _prepare_portal_counter_values(self, counter):
        if counter == "appointment_count":
            return "hospital.appointment", self._appointments_domain(), "read"
        return super()._prepare_portal_counter_values(counter)

    def _get_own_appointment(self, appointment_id):
        """Return the appointment if the current user may read it, else None."""
        try:
            appointment = request.env["hospital.appointment"].browse(appointment_id)
            appointment.check_access("read")
        except (AccessError, MissingError):
            return None
        return appointment

    @http.route("/my/appointments", type="http", auth="user", website=True)
    def portal_my_appointments(self, **kw):
        appointments = request.env["hospital.appointment"].search(
            self._appointments_domain(), order="start desc",
        )
        values = self._prepare_portal_layout_values()
        values.update({"appointments": appointments, "page_name": "appointments"})
        return request.render("hospital_portal.portal_my_appointments", values)

    @http.route("/my/appointments/<int:appointment_id>", type="http", auth="user", website=True)
    def portal_appointment_detail(self, appointment_id, error=None, **kw):
        appointment = self._get_own_appointment(appointment_id)
        if not appointment:
            return request.redirect("/my")
        values = self._prepare_portal_layout_values()
        values.update({
            "appointment": appointment,
            # The patient has no access to prescription lines: read them after the check above.
            "prescription_lines": appointment.sudo().prescription_line_ids,
            "error": error,
            "page_name": "appointment",
        })
        return request.render("hospital_portal.portal_appointment_detail", values)

    @http.route("/my/appointments/new", type="http", auth="user", website=True, methods=["GET"])
    def portal_appointment_new(self, **kw):
        doctors = request.env["hospital.doctor"].sudo().search(
            [("company_id", "=", request.env.company.id)],
        )
        values = self._prepare_portal_layout_values()
        values.update({
            "doctors": [{"id": d.id, "name": d.name} for d in doctors],
            "error": kw.get("error"),
            "page_name": "appointment_new",
        })
        return request.render("hospital_portal.portal_appointment_new", values)

    @http.route("/my/appointments/new", type="http", auth="user", website=True, methods=["POST"])
    def portal_appointment_create(self, doctor_id=None, start=None, **kw):
        patient = request.env["hospital.patient"].search(
            [("partner_id", "=", request.env.user.partner_id.id)], limit=1,
        )
        if not patient:
            return request.redirect("/my/appointments/new?error=no_patient")
        try:
            doctor = request.env["hospital.doctor"].sudo().browse(int(doctor_id)).exists()
            start_dt = datetime.strptime(start, "%Y-%m-%dT%H:%M")
        except (TypeError, ValueError):
            return request.redirect("/my/appointments/new?error=invalid")
        if not doctor or doctor.company_id != request.env.company or start_dt <= datetime.now():
            return request.redirect("/my/appointments/new?error=invalid")

        try:
            appointment = request.env["hospital.appointment"].sudo().create({
                "patient_id": patient.id,
                "doctor_id": doctor.id,
                "start": start_dt,
            })
        except ValidationError:
            return request.redirect("/my/appointments/new?error=unavailable")
        return request.redirect(f"/my/appointments/{appointment.id}")

    @http.route("/my/appointments/<int:appointment_id>/cancel", type="http", auth="user",
                website=True, methods=["POST"])
    def portal_appointment_cancel(self, appointment_id, **kw):
        appointment = self._get_own_appointment(appointment_id)
        if not appointment:
            return request.redirect("/my")
        if not appointment._portal_can_cancel():
            return request.redirect(f"/my/appointments/{appointment_id}?error=cannot_cancel")
        appointment.sudo().action_cancel()
        appointment.sudo().message_post(
            body=request.env._("Cancelled by the patient from the portal."),
            subtype_xmlid="mail.mt_note",
        )
        return request.redirect(f"/my/appointments/{appointment_id}")

    @http.route("/my/appointments/<int:appointment_id>/prescription", type="http", auth="user", website=True)
    def portal_appointment_prescription(self, appointment_id, **kw):
        appointment = self._get_own_appointment(appointment_id)
        if not appointment:
            return request.redirect("/my")
        if appointment.state != "done":
            return request.redirect(f"/my/appointments/{appointment_id}")
        pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
            "hospital.action_report_prescription", appointment.ids,
        )
        return request.make_response(pdf, headers=[
            ("Content-Type", "application/pdf"),
            ("Content-Disposition", f'attachment; filename="{appointment.name}.pdf"'),
        ])
