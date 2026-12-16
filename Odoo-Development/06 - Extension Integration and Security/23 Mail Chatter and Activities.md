---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: chapter
status: complete
---
# 23 Mail, Chatter and Activities

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Mail Mixins|Mail Mixins]]
- [[#Chatter|Chatter]]
- [[#Field Tracking|Field Tracking]]
- [[#Posting Messages|Posting Messages]]
- [[#Followers|Followers]]
- [[#Activities|Activities]]
- [[#Email Templates|Email Templates]]
- [[#إرسال البريد في الـ Development Environment|إرسال البريد في الـ Development Environment]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

في المؤسسة لا يكفي أن يُعرف الوضع الحالي لـ Record، بل يحتاج الموظفون إلى معرفة ما حدث له: من أكد الموعد ومتى، ولماذا أُجّل، وما الملاحظات التي كتبها الزملاء عليه. ويحتاجون أيضًا إلى تنظيم المهام المرتبطة به: الاتصال بالمريض للتذكير، أو متابعة نتيجة تحليل.

يوفر الـ Module المسمى `mail` ذلك لأي Model بالـ Inheritance من Mixins، كما ذكر الفصل 22. ويعرض هذا الفصل هذه الـ Mixins: سجل الرسائل والتعديلات المسمى **Chatter**، وتتبع تغيير الـ Fields، والمتابعين، والأنشطة، وTemplates البريد.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يضيف الـ Chatter والأنشطة إلى Model بـ Inheritance الـ Mail Mixins.
2. يحدد الـ Fields التي يُسجَّل تغييرها في الـ Chatter.
3. ينشر رسائل وملاحظات على الـ Record من الكود، ويميز بين أنواعها.
4. يجدول أنشطة للمستخدمين من الكود.
5. يعرّف Email Template ويرسله عند Event في سير العمل.

---

## Mail Mixins

| الـ Mixin | ما يضيفه |
|---|---|
| `mail.thread` | سجل الرسائل، وتتبع الـ Fields، والمتابعين، والمرفقات |
| `mail.activity.mixin` | الأنشطة المجدولة على الـ Record، والـ Activity View |

```python
class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
```

وهذه Inheritance Prototype كما عرّفها الفصل 22: الـ Model يحتفظ بـ `_name` الخاص به، ويرث Fields الـ Mixins وMethods الخاصة بها. ويُضاف `mail` إلى `depends` في الـ Manifest.

---

## Chatter

يُعرض سجل الرسائل في الـ Form بالـ Element `<chatter/>` بعد الـ `<sheet>`:

```xml
<form>
    <header>...</header>
    <sheet>...</sheet>
    <chatter/>
</form>
```

ويظهر في الـ Chatter:

- **‏Send message:** رسالة تُرسل بالبريد إلى المتابعين.
- **‏Log note:** ملاحظة داخلية لا تُرسل إلى أحد خارج المؤسسة.
- **‏Activities:** جدولة نشاط على الـ Record.
- Record كل ما سبق، مع تغييرات الـ Fields المتتبعة، بترتيب زمني.

> [!NOTE]
> كان الـ Chatter يُضاف في الإصدارات السابقة لـ Odoo 18 بـ Element `<div class="oe_chatter">` يحتوي ثلاثة Fields: `message_follower_ids` و`activity_ids` و`message_ids`. والـ Element `<chatter/>` يحل محل هذه البنية.

![Appointment Chatter](../assets/screenshots/23-mail-chatter-and-activities-1.png)

*الشكل 23.1: الـ Chatter في موعد: تتبع الحالة، وملاحظة داخلية، ونشاط مجدول.*

---

## Field Tracking

تُسجل الـ Attribute `tracking=True` على Field كل تغيير في قيمته رسالةً في الـ Chatter، تبين القيمة القديمة والجديدة ومن غيّرها ومتى:

```python
state = fields.Selection([...], tracking=True)
doctor_id = fields.Many2one("hospital.doctor", tracking=True)
```

ويقبل `tracking` رقمًا بدل `True` لتحديد ترتيب ظهور الـ Fields في رسالة التتبع عندما تتغير عدة Fields معًا، والأصغر أولًا.

والتتبع هو الصورة الكاملة للـ Audit Trail الذي ذكره الفصل 01: فالـ Fields التلقائية `write_uid` و`write_date` تسجل آخر تعديل فقط، أما التتبع فيحفظ تاريخ كل تعديل على الـ Fields المهمة. ولا يُفعَّل على كل Field، لأن كل رسالة تتبع Record في الـ Database، بل على الـ Fields التي يهم تاريخها في العمل.

---

## Posting Messages

ينشر الكود رسالة على الـ Record بالـ Method المسماة `message_post`:

```python
from markupsafe import Markup

appointment.message_post(
    body=Markup("Rescheduled by <b>%s</b>.") % self.env.user.name,
    subtype_xmlid="mail.mt_note",
)
```

| الـ Parameter | المحتوى |
|---|---|
| `body` | نص الرسالة. النص العادي يُرمَّز، وHTML يُمرَّر Object من `Markup` |
| `subtype_xmlid` | نوع الرسالة: `mail.mt_note` لملاحظة داخلية، و`mail.mt_comment` لرسالة تُرسل إلى المتابعين |
| `partner_ids` | ‏Contacts إضافية تُرسل إليها الرسالة |
| `attachment_ids` | مرفقات |

والـ `Markup` Class من الـ Library `markupsafe`، التي تُثبَّت مع Odoo، يمثل نصًا يُعامل على أنه HTML موثوق لا يُرمَّز. ويُبنى الـ HTML بـ `Markup` وعامل `%` بدلًا من تنسيق النصوص بـ f-string، لأن `Markup` يرمّز القيم المدرجة فيه، فلا يستطيع اسم مستخدم أو مريض يحتوي رموز HTML أن يُدرج محتوى في الرسالة.

ويحدد الـ Model Permission النشر بالـ Attribute `_mail_post_access`، وقيمتها الافتراضية `write`: لا ينشر رسالة على الـ Record إلا من يملك Permission تعديله.

---

## Followers

الـ **Followers** Contacts تصلهم رسائل الـ Record وإشعاراته. ويُضاف إليها تلقائيًا منشئ الـ Record، والموظف الذي ينشر على الـ Record رسالة من نوع `mail.mt_comment`. ويُضاف إليها غيرهم من الكود:

```python
appointment.message_subscribe(partner_ids=appointment.patient_id.partner_id.ids)
```

إضافة المريض متابعًا للموعد تعني أن كل رسالة من نوع `mt_comment` تُرسل إلى بريده. أما الملاحظات الداخلية فلا تُرسل إلى أحد. ولذلك يُختار نوع الرسالة بعناية عندما يكون بين المتابعين أشخاص من خارج المؤسسة.

---

## Activities

الـ **Activity** مهمة مجدولة على Record لمستخدم محدد، بنوع وموعد استحقاق، كمكالمة أو بريد أو مهمة عامة. وتظهر في الـ Chatter، وفي قائمة أنشطة المستخدم في الشريط العلوي، وتُعلَّم منتهية عند إنجازها.

```python
appointment.activity_schedule(
    "mail.mail_activity_data_todo",
    date_deadline=fields.Date.context_today(self) + timedelta(days=7),
    summary=self.env._("Follow-up call"),
    user_id=receptionist_user.id,
)
```

| الـ Parameter | المحتوى |
|---|---|
| الـ Parameter الأول | الـ External ID لنوع النشاط، مثل `mail.mail_activity_data_todo` |
| `date_deadline` | تاريخ الاستحقاق |
| ‏`summary` و`note` | عنوان النشاط وتفاصيله |
| `user_id` | المستخدم المكلف، والافتراضي المستخدم الحالي |

ويضيف `mail.activity.mixin` إلى الـ Model Fields للأنشطة، مثل `activity_user_id` و`my_activity_date_deadline`، تُبنى عليها Filters في الـ Search View، كما في تطبيق المستشفى أدناه. ويمكن إضافة `activity` إلى `view_mode` في الـ Action لعرض الـ **Activity View**، وهي Table بالـ Records وأنواع الأنشطة وحالة استحقاقها، ويولّدها Odoo تلقائيًا دون تعريف View لها.

---

## Email Templates

الـ **Email Template** (`mail.template`) Template لبريد يُرسل من Record، بموضوع ومحتوى يتضمنان بيانات الـ Record:

```xml
<record id="mail_template_appointment_confirmed" model="mail.template">
    <field name="name">Appointment: Confirmation</field>
    <field name="model_id" ref="model_hospital_appointment"/>
    <field name="subject">Your appointment {{ object.name }} is confirmed</field>
    <field name="partner_to">{{ object.patient_id.partner_id.id }}</field>
    <field name="body_html" type="html">
        <div>
            <p>Dear <t t-out="object.patient_id.name"/>,</p>
            <p>
                Your appointment with <t t-out="object.doctor_id.name"/>
                on <t t-out="object._get_local_start_display()"/> is confirmed.
            </p>
        </div>
    </field>
</record>
```

| الـ Field | المحتوى |
|---|---|
| `model_id` | الـ Model الذي يُرسل منه الـ Template |
| `subject` | الموضوع، وتُكتب فيه الـ Expressions بين `{{ }}` |
| `partner_to` | ID الـ Contact الذي يُرسل إليه، أو عدة IDs مفصولة بفاصلة |
| `email_to` | عنوان بريد مباشر بدل Contact |
| `body_html` | المحتوى بصيغة QWeb، ويُتاح فيه الـ Record باسم `object` |

ويُرسل الـ Template من الكود:

```python
template = self.env.ref("hospital.mail_template_appointment_confirmed")
template.send_mail(appointment.id)
```

لا يُرسل `send_mail` البريد فورًا، بل يضيفه إلى طابور الرسائل الصادرة، وتُرسل رسائل الطابور بعملية مجدولة. ويقبل `force_send=True` للإرسال الفوري عند الحاجة.

ويستطيع المدير تعديل نص الـ Template من **Settings ‣ Technical ‣ Email Templates** دون تعديل الكود. ولذلك يُعرَّف الـ Template في ملف بـ `noupdate="1"`، حتى لا تستعيد تحديثات الـ Module النص الأصلي، وفق ما شرح الفصل 08.

---

## إرسال البريد في الـ Development Environment

لا يرسل Odoo بريدًا فعليًا ما لم يُعرَّف **Outgoing Mail Server** في **Settings ‣ Technical ‣ Outgoing Mail Servers**. وفي الـ Development Environment لا يُعرَّف عادةً، فتبقى الرسائل في الطابور، ويمكن مراجعة محتواها في **Settings ‣ Technical ‣ Emails**.

وهذا السلوك مقصود في التطوير، لأنه يمنع إرسال رسائل حقيقية من Database تجريبية. وفي Production يُعرّف الـ Server، وهو ما يذكره الفصل 32.

---

## تطبيق على المستشفى

### الـ Manifest

```python
"depends": ["base", "mail"],
```

### الـ Models

**‏`custom-addons/hospital/models/hospital_patient.py`** (التعديلات)

```python
class HospitalPatient(models.Model):
    _name = "hospital.patient"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    # ...

    name = fields.Char(required=True, index="trigram", tracking=True)
    national_id = fields.Char(string="National ID", index=True, copy=False, tracking=True)
```

**‏`custom-addons/hospital/models/hospital_appointment.py`** (التعديلات)

```python
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    # ...

    doctor_id = fields.Many2one(..., tracking=True)
    start = fields.Datetime(..., tracking=True)
    state = fields.Selection([...], tracking=True)

    def action_confirm(self):
        if any(appointment.state != "draft" for appointment in self):
            raise UserError(self.env._("Only draft appointments can be confirmed."))
        self.write({"state": "confirmed"})
        template = self.env.ref("hospital.mail_template_appointment_confirmed")
        for appointment in self:
            if appointment.patient_id.email:
                template.send_mail(appointment.id)

    def action_done(self):
        if any(appointment.state != "confirmed" for appointment in self):
            raise UserError(self.env._("Only confirmed appointments can be marked as done."))
        self.write({"state": "done"})
        for appointment in self.filtered("prescription_line_ids"):
            appointment.activity_schedule(
                "mail.mail_activity_data_todo",
                date_deadline=fields.Date.context_today(self) + timedelta(days=7),
                summary=self.env._("Follow-up on prescription"),
                user_id=appointment.doctor_id.user_id.id or self.env.uid,
            )
```

يُرسل بريد التأكيد للمرضى الذين لهم بريد فقط. وعند إنجاز موعد فيه وصفة، يُجدول للطبيب نشاط متابعة بعد أسبوع. فإذا لم يكن للطبيب حساب في النظام، يُكلف به المستخدم الذي أنجز الموعد.

ويُضاف إلى الـ Wizard الخاص بإعادة الجدولة، الذي بناه الفصل 20، ملاحظة على كل موعد معدَّل، داخل الـ Loop التي تعدّل المواعيد بعد `appointment.write(vals)`، مع إضافة `from markupsafe import Markup` إلى أعلى الملف:

**‏`custom-addons/hospital/wizard/hospital_appointment_reschedule.py`** (الإضافة)

```python
appointment.message_post(
    body=Markup("Rescheduled through the reschedule wizard by %s.") % self.env.user.name,
    subtype_xmlid="mail.mt_note",
)
```

وتتبع `doctor_id` و`start` يسجل القيم القديمة والجديدة تلقائيًا، فتجمع الرسالة سبب التعديل ومحتواه.

### الـ Template

**‏`custom-addons/hospital/data/hospital_mail_template_data.xml`**: Template التأكيد كما في قسم Email Templates، داخل `<odoo noupdate="1">`، ويُضاف إلى `data` في الـ Manifest.

### الـ Views

يُضاف `<chatter/>` بعد `</sheet>` في Form المريض والموعد، و`activity` إلى `view_mode` في Action المواعيد، وFilters الأنشطة إلى الـ Search View الخاص بالمواعيد، بالـ Fields نفسها التي تستخدمها الـ Modules القياسية:

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`** (داخل `<search>`)

```xml
<filter name="filter_my_activities" string="My Activities"
        domain="[('activity_user_id', '=', uid)]"/>
<filter name="filter_late_activities" string="My Late Activities"
        domain="[('my_activity_date_deadline', '&lt;', 'today')]"/>
```

---

## Summary

- يرث الـ Model `mail.thread` للرسائل والتتبع والمتابعين، و`mail.activity.mixin` للأنشطة، ويُضاف `mail` إلى `depends`.
- يُعرض الـ Chatter بالـ Element `<chatter/>` بعد الـ Sheet منذ Odoo 18.
- ‏`tracking=True` يسجل تغييرات الـ Field بقيمها القديمة والجديدة، ويُفعَّل على الـ Fields المهمة فقط.
- ‏`message_post` ينشر ملاحظة بـ `mail.mt_note` أو رسالة للمتابعين بـ `mail.mt_comment`، ويُبنى الـ HTML بـ `Markup`.
- ‏`activity_schedule` يجدول مهمة لمستخدم على الـ Record.
- الـ Email Template يُعرّف بـ `noupdate`، ويُرسل بـ `send_mail` إلى طابور الرسائل الصادرة.
- لا يُرسل البريد فعليًا دون Outgoing Mail Server، وهو السلوك المناسب للـ Development Environment.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Chatter | سجل الرسائل والتعديلات والأنشطة على الـ Record |
| `mail.thread` | ‏Mixin يضيف الرسائل والتتبع والمتابعين |
| `mail.activity.mixin` | ‏Mixin يضيف الأنشطة المجدولة |
| Tracking | تسجيل تغييرات Field في الـ Chatter |
| Log Note | ملاحظة داخلية لا تُرسل خارج المؤسسة |
| Subtype | نوع الرسالة الذي يحدد من تصله |
| Follower | ‏Contact تصله رسائل الـ Record وإشعاراته |
| Activity | مهمة مجدولة على Record لمستخدم محدد |
| Email Template | Template بريد يتضمن بيانات الـ Record (`mail.template`) |
| Mail Queue | طابور الرسائل الصادرة قبل إرسالها |
| `Markup` | Object يمثل HTML آمنًا ويرمّز القيم المدرجة فيه |

---

## Review Questions

**1.** ما الفرق بين ملاحظة بـ `mail.mt_note` ورسالة بـ `mail.mt_comment` على موعد أُضيف إليه المريض متابعًا؟

> [!success]- الإجابة
> الملاحظة داخلية، تظهر في الـ Chatter للموظفين ولا تُرسل إلى أحد. أما الرسالة فتُرسل بالبريد إلى المتابعين، ومنهم المريض. ولذلك تُكتب الملاحظات الطبية والإدارية الداخلية بـ `mt_note`.

**2.** لماذا لا يُفعَّل `tracking=True` على كل Fields الموعد؟

> [!success]- الإجابة
> لأن كل تغيير متتبع يُنشئ Records في الـ Database ويُظهر رسالة في الـ Chatter، فيكبر حجم البيانات ويصعب تمييز التغييرات المهمة. يُفعَّل على الـ Fields التي يهم تاريخها في العمل، كالحالة والطبيب والوقت.

**3.** ما الخطر في الكود التالي؟

```python
appointment.message_post(body=Markup(f"Note from patient: {note}"))
```

> [!success]- الإجابة
> القيمة `note` تُدمج في النص قبل إنشاء الـ `Markup`، فتُعامل كلها HTML آمنًا دون Escaping. فإذا احتوت رموز HTML أو Scripts من المستخدم، تُدرج في الرسالة كما هي. الصحيح `Markup("Note from patient: %s") % note`، فيُرمَّز `note`.

**4.** أكد موظف الاستقبال موعدًا، لكن المريض لم يصله بريد التأكيد. اذكر ثلاثة أسباب محتملة.

> [!success]- الإجابة
> - لا يوجد Outgoing Mail Server معرّف، فبقيت الرسالة في الطابور.
> - ليس للمريض بريد في الـ Contact المرتبط به، فلم يُستدعَ `send_mail`.
> - لم تُنفَّذ بعد العملية المجدولة التي ترسل رسائل الطابور، لأن `send_mail` لا يرسل فورًا.

**5.** لماذا يُعرَّف Email Template في ملف بـ `noupdate="1"`؟

> [!success]- الإجابة
> لأن المدير قد يعدّل نص الـ Template من الواجهة ليناسب أسلوب المستشفى. ودون `noupdate` يعيد كل تحديث للـ Module كتابة النص الأصلي من الملف، فتضيع تعديلاته.

**6.** ما الذي يحدد من يستطيع نشر رسالة على موعد؟

> [!success]- الإجابة
> الـ Attribute `_mail_post_access` في الـ Model، وقيمتها الافتراضية `write`، فلا ينشر إلا من يملك Permission تعديل الموعد وفق الـ Access Records.

---

## Sources

- [Odoo 20 — Mixins and Useful Classes](https://www.odoo.com/documentation/20.0/developer/reference/backend/mixins.html)
- [Odoo 20 — `addons/mail/models/mail_thread.py`](https://github.com/odoo/odoo/blob/20.0/addons/mail/models/mail_thread.py)
- [Odoo 20 — `addons/mail/models/mail_activity_mixin.py`](https://github.com/odoo/odoo/blob/20.0/addons/mail/models/mail_activity_mixin.py)
- [Odoo 20 — `addons/mail/models/mail_template.py`](https://github.com/odoo/odoo/blob/20.0/addons/mail/models/mail_template.py)

---

**Previous:** [22 Inheritance](22%20Inheritance.md) · [Syllabus](../SYLLABUS.md) · **Next:** [24 Integration with Accounting](24%20Integration%20with%20Accounting.md)
