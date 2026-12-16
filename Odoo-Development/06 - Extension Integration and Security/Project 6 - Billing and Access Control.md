---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: project
status: complete
---
# Project 6 — Billing and Access Control

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Access Test Plan|Access Test Plan]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يربط هذا المشروع نظام المستشفى بما حوله: بالـ Contacts، والمحاسبة، والبريد، والجدولة الآلية، ويحكم الـ Permissions على مستوى الـ Record والشركة. وفي نهايته تتحقق كل الـ Requirements العشرة التي حللها Project 1، عدا الحجز من الموقع الذي يبنيه الباب 7.

| الجزء | يعتمد على |
|---|---|
| ربط الـ Contacts بالمرضى | الفصل 22 |
| الـ Chatter والتتبع والـ Templates | الفصل 23 |
| الفوترة في Module مستقل | الفصل 24 |
| Permissions الأطباء والفروع | الفصل 25 |
| التذكير والإلغاء الآلي | الفصل 26 |

---

## Requirements

### 1. `hospital`

- ‏Smart Button في Form الـ Contact بعدد ملفات المرضى.
- ‏Chatter وأنشطة على المريض والموعد، مع تتبع الحالة والطبيب والوقت.
- بريد تأكيد عند تأكيد الموعد، وتذكير قبل يوم، ونشاط متابعة عند إنجاز موعد فيه وصفة.
- إلغاء آلي للمسودات التي مضى وقتها، بملاحظة في الـ Chatter.
- صفحة إعدادات للمستشفى فيها تفعيل التذكير بالمواعيد، ويحترمها الـ Cron.
- الطبيب يرى مرضاه ومواعيده فقط، ويعدّل وصفات مواعيده فقط، وملاحظات الأطباء مخفية عن الاستقبال.
- دعم الفروع: `company_id` على المريض والطبيب والموعد، وعزل بالـ Restrictions، واتساق الشركات.

### 2. `hospital_account`

- منتج الكشف على الطبيب، وزر إنشاء الفاتورة للمواعيد المنتهية، وحالة الدفع في الموعد.
- Permission الفوترة لموظف الاستقبال تُضاف من هذا الـ Module وحده.
- يُثبَّت تلقائيًا عند تثبيت `hospital` و`account`.

### 3. التحقق من الاستقلال

- ‏`hospital` يُثبَّت ويعمل على Database دون `account`.
- تثبيت `account` بعده يثبت `hospital_account` تلقائيًا.

---

## Access Test Plan

أنشئ Database جديدة بالـ Demo Data وشركتين: **Main Hospital** و**North Branch**، ثم أنشئ المستخدمين التاليين:

| المستخدم | الـ Group | الشركات |
|---|---|---|
| `dr.yousef` | ‏Doctor، مرتبط بالطبيب Dr. Yousef Hassan | Main Hospital |
| `dr.omar` | ‏Doctor، مرتبط بالطبيب Dr. Omar Saleh | Main Hospital |
| `reception.main` | Receptionist | Main Hospital |
| `reception.north` | Receptionist | North Branch |
| `manager` | Manager | الشركتان |

ونفّذ الفحوص التالية بكل حساب، وسجّل النتيجة:

| # | الفحص | المتوقع |
|---|---|---|
| 1 | ‏`dr.yousef` يفتح قائمة المواعيد | مواعيده فقط |
| 2 | ‏`dr.yousef` يفتح رابط موعد لـ `dr.omar` مباشرة | رسالة رفض Permission |
| 3 | ‏`dr.yousef` يضيف سطر وصفة إلى موعده | مسموح |
| 4 | ‏`reception.main` تفتح موعدًا | لا يظهر تبويب ملاحظات الطبيب |
| 5 | ‏`reception.north` تفتح قائمة المرضى | مرضى North Branch فقط |
| 6 | ‏`manager` يحجز لمريض من Main Hospital موعدًا مع طبيب من North Branch | رسالة خطأ اتساق الشركات |
| 7 | ‏`reception.main` تنشئ فاتورة لموعد منتهٍ | تُنشأ مسودة |
| 8 | ‏`dr.yousef` يحاول إنشاء فاتورة | لا يظهر الزر، والاستدعاء عبر الـ API يُرفض |

---

## Deliverables

- الـ Modules الاثنان في الـ Repository، `hospital` بإصدار `20.0.1.3.0` و`hospital_account` بإصدار `20.0.1.0.0`.
- ملف `docs/access-test-plan.md` بنتائج الفحوص، وسبب أي اختلاف عن المتوقع ومعالجته.
- ملف `docs/security-review.md` يطبق أسئلة المراجعة الأمنية في الفصل 25 على كل Method تستخدم `sudo` في الـ Modules الاثنين.

---

## Success Criteria

- [ ] كل فحوص الخطة تطابق النتيجة المتوقعة.
- ‏[ ] `hospital` لا يحتوي أي إشارة إلى `account` في الكود أو الـ Manifest.
- [ ] تكرار تنفيذ Cron التذكيرات في اليوم نفسه لا يرسل تذكيرًا مكررًا.
- [ ] لا توجد Restriction مرتبطة بـ Group، ولا Permission دون Group.
- [ ] كل `sudo` في الكود موثق في المراجعة الأمنية بسببه ونطاقه.

---

## Reference Solution

> [!success]- ‏`security/ir.access.csv` النهائي في `hospital`
> ```csv
> id,name,model_id,group_id/id,operation,domain
> access_hospital_patient_receptionist,hospital.patient receptionist,hospital.patient,hospital.group_hospital_receptionist,cru,
> access_hospital_patient_doctor,hospital.patient doctor,hospital.patient,hospital.group_hospital_doctor,r,"[('appointment_ids.doctor_id.user_id', '=', user.id)]"
> access_hospital_patient_manager,hospital.patient manager,hospital.patient,hospital.group_hospital_manager,crud,
> access_hospital_patient_company,hospital.patient company,hospital.patient,,crud,"[('company_id', 'in', company_ids)]"
> access_hospital_specialty_receptionist,hospital.specialty receptionist,hospital.specialty,hospital.group_hospital_receptionist,r,
> access_hospital_specialty_doctor,hospital.specialty doctor,hospital.specialty,hospital.group_hospital_doctor,r,
> access_hospital_specialty_manager,hospital.specialty manager,hospital.specialty,hospital.group_hospital_manager,crud,
> access_hospital_doctor_receptionist,hospital.doctor receptionist,hospital.doctor,hospital.group_hospital_receptionist,r,
> access_hospital_doctor_doctor,hospital.doctor doctor,hospital.doctor,hospital.group_hospital_doctor,r,
> access_hospital_doctor_manager,hospital.doctor manager,hospital.doctor,hospital.group_hospital_manager,crud,
> access_hospital_doctor_company,hospital.doctor company,hospital.doctor,,crud,"[('company_id', 'in', company_ids)]"
> access_hospital_appointment_receptionist,hospital.appointment receptionist,hospital.appointment,hospital.group_hospital_receptionist,cru,
> access_hospital_appointment_doctor,hospital.appointment doctor,hospital.appointment,hospital.group_hospital_doctor,ru,"[('doctor_id.user_id', '=', user.id)]"
> access_hospital_appointment_manager,hospital.appointment manager,hospital.appointment,hospital.group_hospital_manager,crud,
> access_hospital_appointment_company,hospital.appointment company,hospital.appointment,,crud,"[('company_id', 'in', company_ids)]"
> access_hospital_prescription_line_receptionist,hospital.prescription.line receptionist,hospital.prescription.line,hospital.group_hospital_receptionist,r,
> access_hospital_prescription_line_doctor,hospital.prescription.line doctor,hospital.prescription.line,hospital.group_hospital_doctor,crud,"[('appointment_id', 'access', 'write')]"
> access_hospital_prescription_line_manager,hospital.prescription.line manager,hospital.prescription.line,hospital.group_hospital_manager,crud,
> access_hospital_appointment_reschedule_receptionist,hospital.appointment.reschedule receptionist,hospital.appointment.reschedule,hospital.group_hospital_receptionist,crud,
> ```
>
> تقرأ هذه الأسطر بالترتيب: لكل Model، Permissions الأدوار الثلاثة، ثم Restriction الشركة إن وُجدت. والتخصصات وأسطر الوصفة دون Restriction شركة: التخصصات مشتركة بين الفروع، وأسطر الوصفة تتبع Permission الموعد الذي يخضع بدوره لعزل الشركة.

> [!success]- Template التذكير
> ```xml
> <record id="mail_template_appointment_reminder" model="mail.template">
>     <field name="name">Appointment: Reminder</field>
>     <field name="model_id" ref="model_hospital_appointment"/>
>     <field name="subject">Reminder: your appointment {{ object.name }} tomorrow</field>
>     <field name="partner_to">{{ object.patient_id.partner_id.id }}</field>
>     <field name="body_html" type="html">
>         <div>
>             <p>Dear <t t-out="object.patient_id.name"/>,</p>
>             <p>
>                 This is a reminder of your appointment with <t t-out="object.doctor_id.name"/>
>                 tomorrow at <t t-out="object._get_local_start_display()"/>.
>             </p>
>             <p>If you cannot attend, please contact us to reschedule.</p>
>         </div>
>     </field>
> </record>
> ```

> [!success]- نتائج الفحصين 2 و8 بالتفصيل
> **الفحص 2:** يفتح `dr.yousef` رابط موعد لا يحقق الـ Domain الخاص بالـ Permission عليه، فيرفع الـ ORM `AccessError` برسالة تذكر أنه لا يستطيع الوصول إلى Records Appointment. ولا تكشف الرسالة أي بيان من الموعد.
>
> **الفحص 8:** لا يظهر زر Create Invoice لأنه مقيد بـ `groups="hospital.group_hospital_receptionist"`. وعند استدعاء `action_create_invoice` عبر الـ API، يصل التنفيذ إلى `create` على `account.move`، فيرفض الـ ORM العملية لأن Group الأطباء لا يتضمن `account.group_account_invoice`. فالحماية الفعلية من Permissions `account.move`، لا من إخفاء الزر.

> [!success]- ‏`docs/security-review.md` نموذجي
> | الموضع | استخدام `sudo` | السبب | ما يُعاد للمستخدم | التقييم |
> |---|---|---|---|---|
> | `_check_doctor_availability` | ‏`search_count` على المواعيد | فحص التعارض يحتاج رؤية كل مواعيد الطبيب، ومنها ما لا يراه المستخدم | رسالة بوجود تعارض، دون بيانات الموعد الآخر | سليم |
> | `_cron_send_reminders` | قراءة `hospital.send_reminders` من `ir.config_parameter` | Permissions `ir.config_parameter` مقصورة على Group المسؤولين `base.group_system`، و`sudo` يضمن قراءة الإعداد أيًّا كان مستخدم الـ Cron | قيمة منطقية واحدة لا تُعرض لأحد | سليم |
>
> لا يوجد استخدام آخر لـ `sudo` في كود الـ Modules الاثنين. وتعمل الـ Crons بمستخدم الـ Superuser المحدد في `user_id`، وهو قرار في تعريف الـ Cron وليس `sudo` في الكود، ويُوثق في الملف نفسه.

---

**Previous:** [26 Scheduled and Automated Actions](26%20Scheduled%20and%20Automated%20Actions.md) · [Syllabus](../SYLLABUS.md) · **Next:** [27 HTTP Controllers and Portal](../07%20-%20Web%20Layer%20and%20Frontend/27%20HTTP%20Controllers%20and%20Portal.md)
