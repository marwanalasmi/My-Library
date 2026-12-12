---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 7
kind: project
status: complete
---
# Project 7 — Patient Portal and Dashboard

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Security Checklist|Security Checklist]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يفتح هذا المشروع نظام المستشفى على من هم خارجه: المرضى عبر الـ Portal، والأنظمة الأخرى عبر الـ API، ويضيف لوحة معلومات للمدير. وبه يكتمل آخر Requirement من الـ Requirements العشرة التي حللها Project 1: الحجز من موقع المستشفى.

| الجزء | يعتمد على |
|---|---|
| بوابة المرضى | الفصل 27 |
| تكامل مركز الاتصال | الفصل 28 |
| لوحة المعلومات وWidget فصيلة الدم | الفصل 29 |

---

## Requirements

### 1. `hospital_portal`

- بطاقة Appointments في `/my` بعدد مواعيد المريض.
- ‏`/my/appointments`: قائمة مواعيد المريض.
- ‏`/my/appointments/<id>`: تفاصيل الموعد وأدوية الوصفة إن كان منتهيًا، وزر لتنزيل الوصفة PDF.
- ‏`/my/appointments/new`: نموذج حجز ينشئ موعدًا مسودة لأطباء شركة المريض فقط.
- إلغاء الموعد من البوابة إذا كان مسودة أو مؤكدًا، وبقي على موعده أكثر من 24 ساعة.

### 2. تكامل مركز الاتصال

- مستخدم تكامل بصلاحيات الاستقبال وAPI Key.
- الـ Method المسماة `book_for_national_id`.
- ‏Client بلغة Python ينفذ: قائمة مواعيد الغد، وحجزًا لمريض برقم هويته، ومعالجة خطأ التعارض برسالة مفهومة.

### ‏3. `hospital` (الواجهة الأمامية)

- ‏Client Action للوحة المعلومات، في قائمة للمدير فقط.
- ‏Field Widget لفصيلة الدم، مستخدم في Form المريض وقائمته.

---

## Security Checklist

طبّق قبل التسليم الفحوص التالية بحساب مريض في الـ Portal، وسجّل النتيجة:

| # | المحاولة | المتوقع |
|---|---|---|
| 1 | فتح `/my/appointments/<id>` لموعد مريض آخر | التحويل إلى `/my` |
| 2 | تنزيل وصفة موعد مريض آخر بتعديل الرابط | رفض |
| 3 | إرسال نموذج الحجز بمعرف طبيب من شركة أخرى | رفض برسالة |
| 4 | إرسال نموذج الحجز بتاريخ في الماضي | رفض برسالة |
| 5 | إرسال نموذج الحجز دون CSRF Token | رفض الطلب |
| 6 | إلغاء موعد مريض آخر بإرسال معرفه | رفض |
| 7 | إلغاء موعد يبدأ بعد ساعة | رفض برسالة |
| 8 | استدعاء `/json/2/hospital.appointment/search_read` بـ API Key المريض إن أنشأه | لا يظهر إلا ما تسمح به صلاحياته |

---

## Deliverables

- ‏`hospital_portal` في الـ Repository بإصدار `20.0.1.0.0`، و`hospital` بإصدار `20.0.1.4.0`.
- ‏`integrations/hospital_api_client.py` يقرأ إعداداته من Environment Variables.
- ملف `docs/portal-security.md` بنتائج الـ Security Checklist.
- ‏Screenshots للبوابة ولوحة المعلومات في `docs/screenshots/`.

---

## Success Criteria

- [ ] يرى المريض مواعيده فقط، في البوابة وعبر أي رابط مباشر.
- [ ] كل استخدام لـ `sudo` في الـ Controller مسبوق بتحقق من المدخلات، وموثق في `docs/portal-security.md`.
- [ ] الحجز من البوابة يمر بقيد التعارض، ويُرسل بريد التأكيد عندما يؤكده موظف الاستقبال.
- [ ] يحجز الـ Client موعدًا مؤكدًا بطلب واحد، ويظهر في الـ Chatter أن منشئه مستخدم التكامل.
- [ ] لا يحتوي كود الـ Client أي API Key.
- [ ] لوحة المعلومات تجلب بياناتها باستدعاء واحد للـ Server.

---

## Reference Solution

> [!success]- الإلغاء من البوابة
> **‏`custom-addons/hospital_portal/controllers/portal.py`** (الإضافة)
>
> ```python
>     @http.route("/my/appointments/<int:appointment_id>/cancel", type="http", auth="user",
>                 website=True, methods=["POST"])
>     def portal_appointment_cancel(self, appointment_id, **kw):
>         try:
>             appointment = request.env["hospital.appointment"].browse(appointment_id)
>             appointment.check_access("read")
>         except (AccessError, MissingError):
>             return request.redirect("/my")
>         if not appointment._portal_can_cancel():
>             return request.redirect(f"/my/appointments/{appointment_id}?error=cannot_cancel")
>         appointment.sudo().action_cancel()
>         appointment.sudo().message_post(
>             body=request.env._("Cancelled by the patient from the portal."),
>             subtype_xmlid="mail.mt_note",
>         )
>         return request.redirect(f"/my/appointments/{appointment_id}")
> ```
>
> **`custom-addons/hospital_portal/models/hospital_appointment.py`**
>
> ```python
> from datetime import timedelta
>
> from odoo import fields, models
>
>
> class HospitalAppointment(models.Model):
>     _inherit = "hospital.appointment"
>
>     def _portal_can_cancel(self):
>         self.ensure_one()
>         limit = fields.Datetime.now() + timedelta(hours=24)
>         return self.state in ("draft", "confirmed") and self.start > limit
> ```
>
> ولأن `models/` مجلد جديد في الـ Module، يُضاف `custom-addons/hospital_portal/models/__init__.py` بالسطر `from . import hospital_appointment`، ويُضاف السطر `from . import models` إلى `custom-addons/hospital_portal/__init__.py`.
>
> يُتحقق من صلاحية القراءة بحساب المريض أولًا، فلا يصل التنفيذ إلى `sudo` إلا لموعد يخصه. ويُوضع شرط الإلغاء في الـ Model، فيُستخدم في الـ Controller وفي القالب لإظهار الزر أو إخفائه. والـ `sudo` ضروري لأن المريض لا يملك صلاحية تعديل المواعيد، ويُحصر في عملية الإلغاء وملاحظتها.

> [!success]- صفحة التفاصيل: الأدوية وزرا التنزيل والإلغاء
> يُعدَّل الـ Route الخاص بالتفاصيل الذي بناه الفصل 27، ليمرر إلى القالب أسطر الوصفة ورسالة الخطأ التي يعيد إليها الإلغاء المرفوض:
>
> **‏`custom-addons/hospital_portal/controllers/portal.py`** (بدل الـ Method المسماة `portal_appointment_detail`)
>
> ```python
>     @http.route("/my/appointments/<int:appointment_id>", type="http", auth="user", website=True)
>     def portal_appointment_detail(self, appointment_id, error=None, **kw):
>         try:
>             appointment = request.env["hospital.appointment"].browse(appointment_id)
>             appointment.check_access("read")
>         except (AccessError, MissingError):
>             return request.redirect("/my")
>         values = self._prepare_portal_layout_values()
>         values.update({
>             "appointment": appointment,
>             # The patient has no access to prescription lines: read them after the check above.
>             "prescription_lines": appointment.sudo().prescription_line_ids,
>             "error": error,
>             "page_name": "appointment",
>         })
>         return request.render("hospital_portal.portal_appointment_detail", values)
> ```
>
> ويُستبدل قالب التفاصيل كاملًا:
>
> **‏`custom-addons/hospital_portal/views/hospital_portal_templates.xml`** (بدل القالب `portal_appointment_detail`)
>
> ```xml
> <template id="portal_appointment_detail" name="Appointment">
>     <t t-call="portal.portal_layout">
>         <h3 class="mt-3"><span t-field="appointment.name"/></h3>
>         <div t-if="error == 'cannot_cancel'" class="alert alert-warning">
>             This appointment can no longer be cancelled online. Please contact us.
>         </div>
>         <p>
>             <strong>Doctor:</strong> <span t-field="appointment.doctor_id"/><br/>
>             <strong>Date:</strong> <span t-field="appointment.start"/><br/>
>             <strong>Status:</strong> <span t-field="appointment.state"/>
>         </p>
>         <t t-if="appointment.state == 'done'">
>             <h5>Prescription</h5>
>             <ul>
>                 <li t-foreach="prescription_lines" t-as="line">
>                     <span t-field="line.medicine"/> <span t-if="line.dosage" t-field="line.dosage"/>
>                 </li>
>             </ul>
>             <a class="btn btn-primary mb-3"
>                t-attf-href="/my/appointments/{{ appointment.id }}/prescription">Download prescription</a>
>         </t>
>         <form t-if="appointment._portal_can_cancel()" method="post"
>               t-attf-action="/my/appointments/{{ appointment.id }}/cancel">
>             <input type="hidden" name="csrf_token" t-att-value="request.csrf_token()"/>
>             <button type="submit" class="btn btn-outline-danger">Cancel appointment</button>
>         </form>
>     </t>
> </template>
> ```
>
> لا يملك المريض صلاحية على `hospital.prescription.line`، فتُقرأ الأسطر بـ `sudo` في الـ Controller بعد التحقق من أن الموعد له، ويستقبلها القالب جاهزة. ويظهر زر الإلغاء بحسب `_portal_can_cancel`، فلا يرى المريض زرًا سيُرفض طلبه.

> [!success]- تنزيل الوصفة من البوابة
> **‏`custom-addons/hospital_portal/controllers/portal.py`** (الإضافة)
>
> ```python
>     @http.route("/my/appointments/<int:appointment_id>/prescription", type="http", auth="user", website=True)
>     def portal_appointment_prescription(self, appointment_id, **kw):
>         try:
>             appointment = request.env["hospital.appointment"].browse(appointment_id)
>             appointment.check_access("read")
>         except (AccessError, MissingError):
>             return request.redirect("/my")
>         if appointment.state != "done":
>             return request.redirect(f"/my/appointments/{appointment_id}")
>         pdf, _ = request.env["ir.actions.report"].sudo()._render_qweb_pdf(
>             "hospital.action_report_prescription", appointment.ids,
>         )
>         return request.make_response(pdf, headers=[
>             ("Content-Type", "application/pdf"),
>             ("Content-Disposition", f'attachment; filename="{appointment.name}.pdf"'),
>         ])
> ```
>
> يتطلب توليد التقرير قراءة بيانات الطبيب والوصفة التي لا يملك المريض صلاحيتها، فيُنفذ بـ `sudo` بعد التحقق من أن الموعد للمريض، كما في الإلغاء.

> [!success]- معالجة خطأ التعارض في الـ Client
> **‏`integrations/hospital_api_client.py`** (الإضافة، باستخدام `call` و`OdooError` من الفصل 28)
>
> ```python
> try:
>     reference = call(
>         "hospital.appointment", "book_for_national_id",
>         national_id=national_id, doctor_id=doctor_id, start=start,
>     )
>     print(f"Booked and confirmed: {reference}")
> except OdooError as error:
>     if "ValidationError" in str(error):
>         print("The doctor is not available at this time. Choose another slot.")
>     else:
>         raise
> ```

---

**Previous:** [29 OWL and the Web Framework](29%20OWL%20and%20the%20Web%20Framework.md) · [Syllabus](../SYLLABUS.md) · **Next:** [30 Testing](../08%20-%20Quality%20and%20Operations/30%20Testing.md)
