---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: project
status: complete
---
# Project 4 — Appointment Lifecycle

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Verification Script|Verification Script]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يجمع هذا المشروع ما بنته فصول الباب 4 في منطق عمل متكامل للمواعيد: من الحجز وترقيمه، إلى منع التعارض، إلى الانتقال بين الحالات والـ Constraints الخاصة بها. وفي نهايته يصبح الموعد في نظام المستشفى Record محميًا بقواعد العمل، لا مجرد بيانات تُدخل وتُعدَّل بحرية.

| الجزء | يعتمد على |
|---|---|
| البحث والتجميع | الفصلان 13 و14 |
| القيم الافتراضية والتوقيت | الفصل 15 |
| الـ Computed Fields | الفصل 16 |
| الـ Constraints | الفصل 17 |
| سير العمل والترقيم | الفصل 18 |

---

## Requirements

### 1. الموعد

- رقم مرجعي متسلسل بالصيغة `APT/2026/0001`.
- مدة مقترحة من الطبيب قابلة للتعديل، ووقت انتهاء محسوب ومخزن.
- سير العمل كما في الشكل 18.1، بأزرار وشريط حالة.
- منع تعارض مواعيد الطبيب، ومنع حذف الموعد المنتهي، ومنع المدة غير الموجبة.
- تنبيه عند حجز موعد ثانٍ للمريض في اليوم نفسه.
- عدم إمكانية تعديل المريض والطبيب والوقت بعد خروج الموعد من حالة المسودة.

### 2. المريض

- عمر محسوب قابل للبحث، وFilter للمرضى من 65 عامًا فأكثر.
- ‏Contact يُنشأ تلقائيًا، وهاتف وبريد مرتبطان به.
- ‏Smart Button يعرض عدد المواعيد ويفتحها.
- منع تكرار رقم الهوية، ومنع تاريخ ميلاد في المستقبل.

### 3. البحث

- ‏Filters للمواعيد: اليوم، وهذا الأسبوع، والمفتوحة، ومواعيدي.
- تجميع حسب الطبيب والحالة واليوم.
- ‏Action باسم My Appointments للأطباء يفتح مواعيدهم المفتوحة.

---

## Verification Script

اكتب Script Python يُنفَّذ في الـ Odoo Shell الذي عرضه الفصل 06، ويتحقق من القواعد آليًا بدل التجربة اليدوية. يُنشئ الـ Script بياناته الخاصة، ويتحقق من كل قاعدة، ثم يلغي كل ما أنشأه بالـ Rollback، فلا يترك أثرًا في الـ Database.

يتحقق الـ Script على الأقل من:

1. أن الموعد الجديد يحصل على رقم مرجعي يبدأ بـ `APT/`.
2. أن حجز موعد متداخل للطبيب نفسه يرفع `ValidationError`.
3. أن الموعد الملاصق، الذي يبدأ عند نهاية موعد قائم، مسموح.
4. أن تأكيد موعد منتهٍ يرفع `UserError`.
5. أن حذف موعد منتهٍ يرفع `UserError`.
6. أن مريضين برقم الهوية نفسه لا يمكن تسجيلهما.

> [!TIP]
> لاختبار Exception متوقع داخل الـ Shell دون إفساد الـ Transaction، يُستخدم `env.cr.savepoint()`، وهو Context Manager يعيد الـ Database عند حدوث Exception إلى ما قبل الـ Block فقط، ويُبقي ما سبقها:
>
> ```python
> try:
>     with env.cr.savepoint():
>         appointment.action_confirm()
>     print("FAIL: no error raised")
> except UserError:
>     print("OK")
> ```

سيعرض الفصل 30 الطريقة المعتمدة لكتابة هذه الفحوص Tests آلية في الـ Module نفسه، تُنفَّذ مع كل تحديث. أما هذا الـ Script فخطوة أولى نحو ذلك.

---

## Deliverables

- الـ Module محدثًا في الـ Repository، برقم إصدار `20.0.1.1.0` في الـ Manifest.
- ملف `scripts/verify_appointments.py` في جذر المشروع (Project Root)، يحتوي Script التحقق، ويُضاف مجلد `scripts/` إلى ما يتتبعه الـ Repository.
- ملف `docs/workflow.md` يحتوي مخطط سير العمل، وجدولًا بالقواعد ومكان تطبيق كل منها: SQL Constraint، أو Python Constraint، أو Transition Method، أو View.

---

## Success Criteria

- [ ] كل فحوص الـ Script تطبع `OK`.
- [ ] لا يمكن مخالفة أي قاعدة من الـ API، لا من الواجهة فقط.
- [ ] تغيير الطبيب يغير المدة المقترحة، والتعديل اليدوي للمدة يُحفظ.
- [ ] يظهر عدد المواعيد الصحيح في Smart Button المريض.
- [ ] يحمل كل مريض جديد Contact، وتعديل الهاتف من شاشة المريض يظهر في الـ Contact.
- [ ] لا تحتوي الـ Compute Methods بحثًا داخل Loop. ويُستثنى Constraint التعارض `_check_doctor_availability`، لأن كل موعد يُفحص فيه بشرط مختلف (طبيبه ووقته)، فلا يمكن جمعه في Query واحد دون تعقيد لا يبرره عدد الـ Records التي تُحفظ معًا عادةً.

---

## Reference Solution

> [!success]- `models/hospital_appointment.py`
> ```python
> from datetime import timedelta
>
> from odoo import api, fields, models
> from odoo.exceptions import UserError, ValidationError
> from odoo.fields import Domain
>
>
> class HospitalAppointment(models.Model):
>     _name = "hospital.appointment"
>     _description = "Appointment"
>     _order = "start desc"
>
>     @api.model
>     def _default_doctor_id(self):
>         return self.env["hospital.doctor"].search([("user_id", "=", self.env.uid)], limit=1)
>
>     name = fields.Char(string="Reference", required=True, copy=False, default="New")
>     patient_id = fields.Many2one("hospital.patient", required=True, ondelete="restrict", index=True)
>     doctor_id = fields.Many2one(
>         "hospital.doctor", required=True, ondelete="restrict", index=True,
>         default=_default_doctor_id,
>     )
>     start = fields.Datetime(required=True, default=fields.Datetime.now)
>     duration = fields.Float(
>         string="Duration (hours)",
>         compute="_compute_duration", store=True, readonly=False, precompute=True,
>     )
>     end = fields.Datetime(compute="_compute_end", store=True, index=True)
>     state = fields.Selection([
>         ("draft", "Draft"),
>         ("confirmed", "Confirmed"),
>         ("done", "Done"),
>         ("cancelled", "Cancelled"),
>     ], default="draft", required=True)
>     patient_age = fields.Integer(related="patient_id.age")
>     doctor_note = fields.Text()
>     prescription_line_ids = fields.One2many(
>         "hospital.prescription.line", "appointment_id", string="Prescription"
>     )
>
>     _duration_positive = models.Constraint(
>         "CHECK(duration > 0)",
>         "The appointment duration must be positive.",
>     )
>
>     # ------------------------------------------------------------
>     # Compute and onchange
>     # ------------------------------------------------------------
>
>     @api.depends("doctor_id")
>     def _compute_duration(self):
>         for appointment in self:
>             appointment.duration = appointment.doctor_id.appointment_duration or 0.5
>
>     @api.depends("start", "duration")
>     def _compute_end(self):
>         for appointment in self:
>             if appointment.start:
>                 appointment.end = appointment.start + timedelta(hours=appointment.duration)
>             else:
>                 appointment.end = False
>
>     @api.onchange("patient_id", "start")
>     def _onchange_patient_same_day(self):
>         if not (self.patient_id and self.start):
>             return
>         day_start = self.start.replace(hour=0, minute=0, second=0)
>         same_day = self.env["hospital.appointment"].search_count([
>             ("patient_id", "=", self.patient_id.id),
>             ("id", "!=", self._origin.id),
>             ("state", "in", ["draft", "confirmed"]),
>             ("start", ">=", day_start),
>             ("start", "<", day_start + timedelta(days=1)),
>         ])
>         if same_day:
>             return {
>                 "warning": {
>                     "title": self.env._("Existing appointment"),
>                     "message": self.env._("This patient already has an open appointment on the same day."),
>                     "type": "notification",
>                 },
>             }
>
>     # ------------------------------------------------------------
>     # Constraints
>     # ------------------------------------------------------------
>
>     @api.constrains("doctor_id", "start", "duration", "state")
>     def _check_doctor_availability(self):
>         for appointment in self:
>             if appointment.state == "cancelled":
>                 continue
>             overlap = Domain.AND([
>                 Domain("id", "!=", appointment.id),
>                 Domain("doctor_id", "=", appointment.doctor_id.id),
>                 Domain("state", "!=", "cancelled"),
>                 Domain("start", "<", appointment.end),
>                 Domain("end", ">", appointment.start),
>             ])
>             if self.sudo().search_count(overlap, limit=1):
>                 raise ValidationError(self.env._(
>                     "%(doctor)s already has an appointment overlapping %(start)s.",
>                     doctor=appointment.doctor_id.name,
>                     start=appointment._get_local_start_display(),
>                 ))
>
>     @api.ondelete(at_uninstall=False)
>     def _unlink_except_done(self):
>         if any(appointment.state == "done" for appointment in self):
>             raise UserError(self.env._("Completed appointments cannot be deleted."))
>
>     # ------------------------------------------------------------
>     # CRUD
>     # ------------------------------------------------------------
>
>     @api.model_create_multi
>     def create(self, vals_list):
>         for vals in vals_list:
>             if vals.get("name", "New") == "New":
>                 vals["name"] = self.env["ir.sequence"].next_by_code("hospital.appointment") or "New"
>         return super().create(vals_list)
>
>     # ------------------------------------------------------------
>     # Actions
>     # ------------------------------------------------------------
>
>     def action_confirm(self):
>         if any(appointment.state != "draft" for appointment in self):
>             raise UserError(self.env._("Only draft appointments can be confirmed."))
>         self.write({"state": "confirmed"})
>
>     def action_done(self):
>         if any(appointment.state != "confirmed" for appointment in self):
>             raise UserError(self.env._("Only confirmed appointments can be marked as done."))
>         self.write({"state": "done"})
>
>     def action_cancel(self):
>         if any(appointment.state not in ("draft", "confirmed") for appointment in self):
>             raise UserError(self.env._("Only draft or confirmed appointments can be cancelled."))
>         self.write({"state": "cancelled"})
>
>     def action_draft(self):
>         if any(appointment.state != "cancelled" for appointment in self):
>             raise UserError(self.env._("Only cancelled appointments can be reset to draft."))
>         self.write({"state": "draft"})
>
>     # ------------------------------------------------------------
>     # Helpers
>     # ------------------------------------------------------------
>
>     def _get_local_start_display(self):
>         self.ensure_one()
>         tz = self.patient_id.partner_id.tz or self.env.context.get("tz") or self.env.user.tz
>         local_start = fields.Datetime.context_timestamp(self.with_context(tz=tz), self.start)
>         return local_start.strftime("%Y-%m-%d %H:%M")
>
>
> class HospitalPrescriptionLine(models.Model):
>     _name = "hospital.prescription.line"
>     _description = "Prescription Line"
>     _rec_name = "medicine"
>
>     appointment_id = fields.Many2one("hospital.appointment", required=True, ondelete="cascade", index=True)
>     medicine = fields.Char(required=True)
>     dosage = fields.Char()
>     duration_days = fields.Integer(string="Duration (days)")
> ```
>
> رُتبت الـ Methods في مجموعات تفصلها تعليقات، وهو تنظيم تتبعه الـ Modules القياسية: الـ Fields، ثم الـ Compute والـ Onchange، ثم الـ Constraints، ثم الـ CRUD، ثم الـ Actions، ثم الـ Helpers.

> [!success]- `scripts/verify_appointments.py`
> ```python
> # Run with:
> #   .venv/bin/python odoo/odoo-bin shell -c config/odoo.conf -d hospital_dev < scripts/verify_appointments.py
> from datetime import datetime
>
> from odoo.exceptions import UserError, ValidationError
>
>
> def expect(exception, label, func):
>     try:
>         with env.cr.savepoint():
>             func()
>         print(f"FAIL  {label}: no {exception.__name__} raised")
>     except exception:
>         print(f"OK    {label}")
>
>
> Appointment = env["hospital.appointment"]
> doctor = env["hospital.doctor"].create({"name": "Verification Doctor", "appointment_duration": 0.5})
> patient = env["hospital.patient"].create({"name": "Verification Patient", "national_id": "VERIFY-001"})
> base = {"patient_id": patient.id, "doctor_id": doctor.id}
>
> first = Appointment.create({**base, "start": datetime(2030, 1, 1, 9, 0)})
> print("OK   " if first.name.startswith("APT/") else "FAIL ", " sequence:", first.name)
>
> expect(ValidationError, "overlapping appointment rejected",
>        lambda: Appointment.create({**base, "start": datetime(2030, 1, 1, 9, 15)}))
>
> adjacent = Appointment.create({**base, "start": datetime(2030, 1, 1, 9, 30)})
> print("OK    adjacent appointment allowed:", adjacent.name)
>
> first.action_confirm()
> first.action_done()
> expect(UserError, "confirming a done appointment rejected", first.action_confirm)
> expect(UserError, "deleting a done appointment rejected", first.unlink)
>
> expect(Exception, "duplicate national ID rejected",
>        lambda: env["hospital.patient"].create({"name": "Duplicate", "national_id": "VERIFY-001"}))
>
> env.cr.rollback()
> print("Rolled back: no data was kept.")
> ```
>
> يُلتقط في الفحص الأخير الـ Exception العام `Exception`، لأن مخالفة SQL Constraint يرفعها PostgreSQL عبر طبقة الـ Database، لا `ValidationError` من Python. وينتهي الـ Script بـ `env.cr.rollback()`، فلا تبقى بيانات التحقق في الـ Database.

> [!success]- ‏Header وSheet في Form الموعد
> ```xml
> <form>
>     <header>
>         <button name="action_confirm" string="Confirm" type="object"
>                 class="btn-primary" invisible="state != 'draft'"/>
>         <button name="action_done" string="Mark as Done" type="object"
>                 class="btn-primary" invisible="state != 'confirmed'"
>                 groups="hospital.group_hospital_doctor"/>
>         <button name="action_cancel" string="Cancel" type="object"
>                 invisible="state not in ('draft', 'confirmed')"
>                 confirm="Cancel this appointment?"/>
>         <button name="action_draft" string="Reset to Draft" type="object"
>                 invisible="state != 'cancelled'"/>
>         <field name="state" widget="statusbar" statusbar_visible="draft,confirmed,done"/>
>     </header>
>     <sheet>
>         <div class="oe_title">
>             <h1><field name="name" readonly="1"/></h1>
>         </div>
>         <group>
>             <group>
>                 <field name="patient_id" options="{'no_create': True}" readonly="state != 'draft'"/>
>                 <field name="patient_age"/>
>                 <field name="doctor_id" options="{'no_create': True}" readonly="state != 'draft'"/>
>             </group>
>             <group>
>                 <field name="start" readonly="state != 'draft'"/>
>                 <field name="duration" widget="float_time" readonly="state != 'draft'"/>
>                 <field name="end"/>
>             </group>
>         </group>
>         <notebook>
>             <page string="Prescription" name="prescription">
>                 <field name="prescription_line_ids" readonly="state in ('done', 'cancelled')">
>                     <list editable="bottom">
>                         <field name="medicine"/>
>                         <field name="dosage"/>
>                         <field name="duration_days"/>
>                     </list>
>                 </field>
>             </page>
>             <page string="Doctor Notes" name="doctor_notes">
>                 <field name="doctor_note" readonly="state in ('done', 'cancelled')"/>
>             </page>
>         </notebook>
>     </sheet>
> </form>
> ```

---

**Previous:** [18 Business Workflows](18%20Business%20Workflows.md) · [Syllabus](../SYLLABUS.md) · **Next:** [19 Advanced Views](../05%20-%20User%20Interface/19%20Advanced%20Views.md)
