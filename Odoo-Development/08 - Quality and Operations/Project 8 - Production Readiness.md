---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 8
kind: project
status: complete
---
# Project 8 — Production Readiness

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يجهّز هذا المشروع نظام المستشفى للتشغيل الفعلي: Tests آلية تحمي قواعده، وقياس لأدائه ببيانات كبيرة، وإعدادات Production، وترجمة عربية، وسياسة Backup مختبرة. وهو آخر مشروع قبل المشروع الختامي.

| الجزء | يعتمد على |
|---|---|
| الـ Tests | الفصل 30 |
| الأداء والـ Logging | الفصل 31 |
| الـ Deployment والـ Backup | الفصل 32 |
| الترجمة والـ Upgrade | الفصل 33 |

---

## Requirements

### 1. الـ Tests

Tests آلية في الـ Modules الثلاثة تغطي على الأقل:

| الـ Module | ما يُختبر |
|---|---|
| `hospital` | الترقيم، ومنع التعارض، والمواعيد الملاصقة، وسير العمل، ومنع الحذف، وتفرد رقم الهوية، والمدة المقترحة بـ `Form`، وجدول الـ Permissions كاملًا، وCron التذكيرات دون تكرار |
| `hospital_account` | إنشاء الفاتورة من موعد منتهٍ، ورفضها لموعد غير منتهٍ أو مفوتر، وحالة الدفع |
| `hospital_portal` | أن المريض يرى مواعيده فقط، ورفض الحجز في وقت محجوز، ورفض إلغاء موعد قريب |

### 2. الأداء

- ‏Blueprint يولد عشرة آلاف مريض وخمسين ألف موعد دون تعارض.
- قياس قبل التحسين وبعده لثلاث عمليات: فتح قائمة المواعيد، ولوحة المعلومات، وتقرير الجدول اليومي لعشرة أطباء.
- ‏Logging في الـ Crons بعدد ما عولج.

### 3. الـ Deployment

- ‏`config/odoo.conf.production.example` بإعدادات الفصل 32.
- ‏`deploy/odoo.service` لـ systemd.
- ‏`deploy/backup.sh` يأخذ Backup يوميًا بـ `db dump`، ويحتفظ بآخر سبع نسخ.
- ترجمة عربية كاملة للـ Modules الثلاثة في `i18n/ar.po`.
- ‏Migration Script لإعادة تسمية `doctor_note` إلى `clinical_note` مع Test يتحقق من بقاء البيانات.

---

## Deliverables

- الـ Modules بإصداراتها الجديدة، وكل الـ Tests ناجحة.
- ‏`docs/performance.md`: جدول القياس قبل التحسين وبعده، والتحسينات المطبقة.
- ‏`docs/deployment.md`: خطوات نشر النظام على Server جديد، من تثبيت المتطلبات إلى أول Backup.
- ‏`docs/restore-test.md`: نتيجة تجربة استعادة Backup على Database جديدة بـ `--neutralize`.

---

## Success Criteria

- ‏[ ] `--test-tags /hospital,/hospital_account,/hospital_portal` ينجح على Database جديدة.
- [ ] لا يتجاوز عدد Queries فتح قائمة المواعيد عددًا ثابتًا مهما زاد عدد الـ Records.
- [ ] لا يحتوي أي ملف في الـ Repository سرًا حقيقيًا.
- [ ] تُستعاد نسخة الـ Backup بنجاح، والـ Crons وServers البريد معطلة فيها.
- [ ] تظهر الواجهة كاملة بالعربية، بما فيها رسائل الأخطاء وTemplates البريد.
- [ ] يبقى نص ملاحظات الأطباء القائمة بعد إعادة تسمية الـ Field.

---

## Reference Solution

> [!success]- `deploy/backup.sh`
> **`deploy/backup.sh`**
>
> ```bash
> #!/usr/bin/env bash
> # Daily Odoo backup: database + filestore, keeps the last 7 dumps.
> set -euo pipefail
>
> ODOO_DIR=/opt/odoo
> CONFIG=/etc/odoo/odoo.conf
> DB=hospital_prod
> BACKUP_DIR=/var/backups/odoo
> KEEP=7
>
> mkdir -p "$BACKUP_DIR"
> FILE="$BACKUP_DIR/${DB}_$(date +%F_%H%M).zip"
>
> "$ODOO_DIR/.venv/bin/python" "$ODOO_DIR/odoo/odoo-bin" db -c "$CONFIG" dump "$DB" "$FILE"
>
> ls -1t "$BACKUP_DIR"/"${DB}"_*.zip | tail -n +$((KEEP + 1)) | xargs -r rm --
> ```
>
> يُشغَّل يوميًا من `cron` في نظام التشغيل (لا من Crons الـ Odoo) بمستخدم `odoo`، بسطر في `crontab -u odoo -e` مثل:
>
> ```text
> 30 2 * * * /opt/odoo/deploy/backup.sh
> ```
>
> ويُنقل الملف بعده إلى تخزين خارج الـ Server. ويُختبر بالاستعادة الدورية كما يطلب المشروع.

> [!success]- Test الـ Cron دون تكرار
> **`custom-addons/hospital/tests/test_reminders.py`**
>
> ```python
> from datetime import timedelta
> from unittest.mock import patch
>
> from odoo import fields
>
> from .common import HospitalTestCommon
>
>
> class TestReminders(HospitalTestCommon):
>
>     def test_reminder_is_sent_once(self):
>         # Outside a running cron, _commit_progress calls cr.commit(),
>         # which TransactionCase forbids: replace it for this test.
>         self.startPatcher(patch.object(
>             self.env.registry["ir.cron"], "_commit_progress", return_value=float("inf"),
>         ))
>         self.patient.email = "patient@example.com"
>         tomorrow = fields.Datetime.now().replace(hour=9, minute=0, second=0) + timedelta(days=1)
>         appointment = self.env["hospital.appointment"].create({
>             "patient_id": self.patient.id,
>             "doctor_id": self.doctor.id,
>             "start": tomorrow,
>         })
>         appointment.action_confirm()
>
>         Appointment = self.env["hospital.appointment"]
>         Appointment._cron_send_reminders()
>         self.assertTrue(appointment.reminder_sent)
>
>         mails_before = self.env["mail.mail"].search_count([("model", "=", "hospital.appointment")])
>         Appointment._cron_send_reminders()
>         mails_after = self.env["mail.mail"].search_count([("model", "=", "hospital.appointment")])
>         self.assertEqual(mails_before, mails_after)
> ```
>
> يُضاف الملف إلى `tests/__init__.py` بالسطر `from . import test_reminders`. ويتحقق الـ Test من أن التنفيذ الثاني لا يضيف رسائل.
>
> يستدعي الـ Test الـ Cron Method مباشرة، أي خارج تنفيذ Cron فعلي، فتستدعي `_commit_progress` الأمر `cr.commit()`، وهو ممنوع في `TransactionCase` ويرفع `AssertionError` (الفصل 30). ولذلك يستبدل `patch.object` من `unittest.mock` الـ Method في Class الـ Model المسجل (`self.env.registry["ir.cron"]`) بنسخة لا تفعل شيئًا، ويلغي `startPatcher` هذا الاستبدال تلقائيًا عند انتهاء الـ Test. والبديل في مشروع حقيقي فصل منطق المعالجة في Method لا تستدعي `_commit_progress`، يختبرها الـ Test، ويستدعيها الـ Cron.

> [!success]- ‏Blueprint المواعيد
> **‏`custom-addons/hospital/populate/hospital_populate.xml`** (يُضاف بعد Blueprint المرضى من الفصل 31)
>
> ```xml
> <record id="fake_hospital_full" model="populate.blueprint">
>     <field name="name">Hospital - Full</field>
>     <field name="definition_xml" type="xml">
>         <create model="hospital.doctor" count="50" id="doctors">
>             <field name="name" generator="fake.name"/>
>         </create>
>         <create model="hospital.patient" count="10000" id="patients">
>             <field name="name" generator="fake.name"/>
>             <field name="phone" generator="fake.phone_number"/>
>         </create>
>         <function model="hospital.patient" name="_populate_appointments" ref="patients" batched="True"/>
>     </field>
> </record>
> ```
>
> يستدعي الـ Element `<function>` بعد إنشاء المرضى الـ Method المسماة `_populate_appointments` على كل دفعة منهم (`batched="True"`). ولا تُولَّد أوقات المواعيد عشوائيًا، لأن الـ Blueprint ينشئ الـ Records بالـ ORM فتمر بـ Constraint التعارض، والأوقات العشوائية لخمسين ألف موعد ستتعارض حتمًا.
>
> **‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافة)
>
> ```python
>     def _populate_appointments(self, per_patient=5):
>         """Create non-overlapping appointments for these patients (performance tests).
>
>         Called by the ``fake_hospital_full`` populate blueprint. Each appointment takes
>         the next half-hour slot of the next doctor, computed from the patient id, so
>         separate batches never collide.
>         """
>         doctors = self.env["hospital.doctor"].search([], order="id")
>         base = datetime.combine(fields.Date.today() + timedelta(days=1), time(6, 0))
>         vals_list = []
>         for patient in self:
>             for k in range(per_patient):
>                 slot = patient.id * per_patient + k
>                 vals_list.append({
>                     "patient_id": patient.id,
>                     "doctor_id": doctors[slot % len(doctors)].id,
>                     "start": base + timedelta(minutes=30 * (slot // len(doctors))),
>                     "duration": 0.5,
>                 })
>         return self.env["hospital.appointment"].create(vals_list)
> ```
>
> يُحسب لكل موعد رقم Slot من ID المريض، فيأخذ الطبيب التالي ونصف الساعة التالية في جدوله. ولأن الحساب يعتمد على الـ ID لا على ترتيب التنفيذ، لا تتعارض الدفعات المختلفة. وتُضاف إلى أعلى الملف `from datetime import datetime, time, timedelta`. ويُنفَّذ الـ Blueprint بعد تحديث `populate` بالأمر:
>
> ```bash
> .venv/bin/python odoo/odoo-bin populate -c config/odoo.conf -d hospital_perf -b hospital.fake_hospital_full
> ```
>
> جُرِّب هذا الحل على Odoo 20، فأنشأ عشرة آلاف مريض وخمسين طبيبًا وخمسين ألف موعد في نحو ثلاث دقائق.

---

**Previous:** [33 Translations and Upgrades](33%20Translations%20and%20Upgrades.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Capstone Project](../09%20-%20Capstone/Capstone%20Project.md)
