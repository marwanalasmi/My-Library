---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 5
kind: project
status: complete
---
# Project 5 — Scheduling and Reports

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يحول هذا المشروع نظام المستشفى من نظام إدخال بيانات إلى أداة عمل يومية: تقويم يدير به موظف الاستقبال المواعيد، وأدوات لإعادة الجدولة، وتحليلات للمدير، ومستندات مطبوعة. ويتضمن جزءًا مستقلًا يبنيه الطالب دون مثال مباشر في الفصول: تقرير الجدول اليومي للطبيب.

| الجزء | يعتمد على |
|---|---|
| الواجهات التحليلية والتقويم | الفصل 19 |
| البيانات المرجعية والتجريبية | الفصل 08 |
| إعادة الجدولة | الفصل 20 |
| الوصفة الطبية والجدول اليومي | الفصل 21 |

---

## Requirements

### 1. الواجهات

- ‏Action المواعيد يفتح على Calendar View بمقياس الأسبوع، ملونًا بحسب الطبيب، مع تصفية الأطباء.
- ‏Kanban View للمواعيد مجمعة بحسب الحالة، دون سحب بين الـ Columns.
- ‏Menu **Reporting** للمديرين، يفتح Pivot وGraph للمواعيد.
- ‏Decorations في List المواعيد بحسب الحالة والأولوية.

### 2. البيانات

- أربعة تخصصات أساسية في `data` بـ `noupdate`.
- ‏Demo Data تتضمن ثلاثة أطباء، وخمسة مرضى، وثمانية مواعيد في الأيام الثلاثة القادمة بحالات مختلفة، دون تعارض.

### 3. إعادة الجدولة

‏Wizard إعادة الجدولة كما في الفصل 20، متاحًا من قائمة Actions في الـ List والـ Form، ومن زر في Form الموعد.

### 4. الوصفة الطبية

تقرير الوصفة الطبية كما في الفصل 21، يظهر في قائمة Print للمواعيد.

### 5. الجدول اليومي للطبيب

تقرير جديد يُطبع من Form الطبيب أو من قائمة الأطباء، ويعرض لكل طبيب محدد مواعيده لليوم الحالي في صفحة مستقلة:

- اسم الطبيب وتخصصاته وتاريخ اليوم.
- جدول بالمواعيد غير الملغاة مرتبة بالوقت: الوقت بتوقيت المستخدم، والرقم المرجعي، واسم المريض وعمره، والحالة.
- رسالة "No appointments today" إذا لم توجد مواعيد.
- عدد المواعيد وإجمالي ساعاتها في أسفل الصفحة.

يُبنى التقرير بـ `AbstractModel` خاص به، يحسب مواعيد كل الأطباء المطبوعين بـ Query بحث واحد.

---

## Deliverables

- الـ Module محدثًا برقم إصدار `20.0.1.2.0`.
- ثلاثة ملفات PDF في `docs/samples/`: وصفة طبية، وجدول يومي لطبيب واحد، وجدول يومي لعدة أطباء.
- ‏Screenshots للتقويم والـ Kanban والـ Pivot في `docs/screenshots/`.

---

## Success Criteria

- [ ] يُثبَّت الـ Module بالـ Demo Data (بالخيار `--with-demo`) على Database جديدة دون أخطاء، أي أن مواعيد الـ Demo Data لا تتعارض.
- [ ] نقل موعد في التقويم إلى وقت متعارض يُرفض ويعود الموعد إلى مكانه.
- [ ] تغيير اسم تخصص ثم تحديث الـ Module لا يعيد الاسم القديم.
- [ ] تعمل إعادة الجدولة على عدة مواعيد، وتُرفض كلها إذا تعارض أحدها.
- [ ] يُطبع الجدول اليومي لعدة أطباء في ملف واحد، بصفحة لكل طبيب.
- [ ] يعرض الجدول اليومي الأوقات بتوقيت المستخدم، لا بتوقيت UTC.
- [ ] لا يحتوي الـ Report Model بحثًا داخل Loop على الأطباء.

---

## Reference Solution

> [!success]- `demo/hospital_demo.xml`
> ```xml
> <?xml version="1.0" encoding="utf-8"?>
> <odoo>
>     <record id="partner_city_hospital" model="res.partner">
>         <field name="name">City Hospital</field>
>         <field name="is_company" eval="True"/>
>         <field name="country_id" ref="base.sa"/>
>         <field name="email">info@cityhospital.example</field>
>     </record>
>
>     <record id="doctor_yousef" model="hospital.doctor">
>         <field name="name">Dr. Yousef Hassan</field>
>         <field name="specialty_ids" eval="[Command.set([ref('specialty_cardiology')])]"/>
>     </record>
>     <record id="doctor_omar" model="hospital.doctor">
>         <field name="name">Dr. Omar Saleh</field>
>         <field name="appointment_duration">0.25</field>
>         <field name="specialty_ids" eval="[Command.set([ref('specialty_pediatrics'), ref('specialty_general')])]"/>
>     </record>
>
>     <record id="patient_fahad" model="hospital.patient">
>         <field name="name">Fahad Ahmed</field>
>         <field name="gender">male</field>
>         <field name="birth_date">1990-04-12</field>
>         <field name="blood_type">o+</field>
>     </record>
>     <record id="patient_khalid" model="hospital.patient">
>         <field name="name">Khalid Nasser</field>
>         <field name="gender">male</field>
>         <field name="birth_date">1955-09-30</field>
>     </record>
>
>     <record id="appointment_demo_1" model="hospital.appointment">
>         <field name="patient_id" ref="patient_fahad"/>
>         <field name="doctor_id" ref="doctor_yousef"/>
>         <field name="start" eval="(DateTime.today() + relativedelta(days=1)).strftime('%Y-%m-%d 06:00:00')"/>
>         <field name="state">confirmed</field>
>     </record>
>     <record id="appointment_demo_2" model="hospital.appointment">
>         <field name="patient_id" ref="patient_khalid"/>
>         <field name="doctor_id" ref="doctor_omar"/>
>         <field name="start" eval="(DateTime.today() + relativedelta(days=1)).strftime('%Y-%m-%d 07:00:00')"/>
>     </record>
> </odoo>
> ```
>
> تُكتب الأوقات بتوقيت UTC كما يُخزَّن الـ `Datetime`. ويُنشئ تحميل المرضى Contact لكل منهم بفضل تعديل `create` في الفصل 18، وتمر المواعيد بـ Constraint التعارض، فإذا تعارض موعدان يفشل تحميل الـ Demo Data. والـ Records الواردة هنا جزء من الملف. ويوجد الملف الكامل، بثلاثة أطباء وخمسة مرضى وثمانية مواعيد بحالات مختلفة، في `code/hospital/demo/hospital_demo.xml`.

> [!success]- `report/hospital_daily_schedule_report.py`
> ```python
> from collections import defaultdict
>
> from odoo import api, fields, models
>
>
> class ReportDailySchedule(models.AbstractModel):
>     _name = "report.hospital.report_daily_schedule"
>     _description = "Doctor Daily Schedule"
>
>     @api.model
>     def _get_report_values(self, docids, data=None):
>         doctors = self.env["hospital.doctor"].browse(docids)
>         appointments = self.env["hospital.appointment"].search([
>             ("doctor_id", "in", doctors.ids),
>             ("state", "!=", "cancelled"),
>             ("start", ">=", "today"),
>             ("start", "<", "today +1d"),
>         ], order="start")
>
>         by_doctor = defaultdict(lambda: self.env["hospital.appointment"])
>         for appointment in appointments:
>             by_doctor[appointment.doctor_id] |= appointment
>
>         return {
>             "doc_ids": docids,
>             "doc_model": "hospital.doctor",
>             "docs": doctors,
>             "appointments_by_doctor": by_doctor,
>             "today": fields.Date.context_today(self),
>         }
> ```
>
> يُبحث عن مواعيد كل الأطباء في Query واحد، ثم تُوزع عليهم في الذاكرة. وتُحسب حدود اليوم بالقيم النسبية `"today"` و`"today +1d"`، فتُطبق الـ Timezone للمستخدم.

> [!success]- `report/hospital_daily_schedule_report.xml`
> ```xml
> <?xml version="1.0" encoding="utf-8"?>
> <odoo>
>     <record id="action_report_daily_schedule" model="ir.actions.report">
>         <field name="name">Daily Schedule</field>
>         <field name="model">hospital.doctor</field>
>         <field name="report_type">qweb-pdf</field>
>         <field name="report_name">hospital.report_daily_schedule</field>
>         <field name="print_report_name">'Schedule - %s' % object.name</field>
>         <field name="binding_model_id" ref="model_hospital_doctor"/>
>         <field name="binding_type">report</field>
>     </record>
>
>     <template id="report_daily_schedule">
>         <t t-call="web.html_container">
>             <t t-foreach="docs" t-as="doc">
>                 <t t-set="appointments" t-value="appointments_by_doctor[doc]"/>
>                 <t t-call="web.external_layout">
>                     <div class="page">
>                         <h2 t-field="doc.name"/>
>                         <p>
>                             <span t-out="', '.join(doc.specialty_ids.mapped('name'))"/>
>                             <span class="float-end" t-out="today"/>
>                         </p>
>
>                         <table class="table table-sm mt-3" t-if="appointments">
>                             <thead>
>                                 <tr>
>                                     <th>Time</th>
>                                     <th>Reference</th>
>                                     <th>Patient</th>
>                                     <th class="text-end">Age</th>
>                                     <th>Status</th>
>                                 </tr>
>                             </thead>
>                             <tbody>
>                                 <tr t-foreach="appointments" t-as="appointment">
>                                     <td><span t-field="appointment.start" t-options='{"widget": "datetime", "time_only": True}'/></td>
>                                     <td><span t-field="appointment.name"/></td>
>                                     <td><span t-field="appointment.patient_id"/></td>
>                                     <td class="text-end" t-out="appointment.patient_id.age"/>
>                                     <td><span t-field="appointment.state"/></td>
>                                 </tr>
>                             </tbody>
>                         </table>
>                         <p t-else="" class="mt-3 text-muted">No appointments today.</p>
>
>                         <p t-if="appointments" class="mt-3">
>                             <strong t-out="len(appointments)"/> appointment(s),
>                             <strong t-out="'%.2f' % sum(appointments.mapped('duration'))"/> hour(s).
>                         </p>
>                     </div>
>                 </t>
>             </t>
>         </t>
>     </template>
> </odoo>
> ```
>
> يعرض `t-field` مع الخيار `time_only` الوقت بتوقيت المستخدم دون التاريخ. ويُقرأ `appointments_by_doctor[doc]` من `defaultdict`، فيُرجع Recordset فارغًا للطبيب الذي ليست له مواعيد بدل خطأ.

> [!success]- إضافة الـ Report Models إلى `__init__.py`
> ```python
> # hospital/__init__.py
> from . import models
> from . import report
> from . import wizard
> ```
>
> ```python
> # hospital/report/__init__.py
> from . import hospital_prescription_report
> from . import hospital_daily_schedule_report
> ```

> [!success]- إضافة الملفات إلى `__manifest__.py`
> ```python
> "data": [
>     # ... previous files
>     "report/hospital_prescription_report.xml",
>     "report/hospital_daily_schedule_report.xml",
>     "views/hospital_menus.xml",
> ],
> "demo": [
>     "demo/hospital_demo.xml",
> ],
> ```
>
> يُضاف ملفا التقريرين إلى `data`، وملف الـ Demo Data إلى `demo` لا إلى `data`، كما شرح الفصل 08.

---

**Previous:** [21 QWeb and PDF Reports](21%20QWeb%20and%20PDF%20Reports.md) · [Syllabus](../SYLLABUS.md) · **Next:** [22 Inheritance](../06%20-%20Extension%20Integration%20and%20Security/22%20Inheritance.md)
