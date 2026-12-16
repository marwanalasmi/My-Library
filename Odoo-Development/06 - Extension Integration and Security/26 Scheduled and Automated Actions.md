---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: chapter
status: complete
---
# 26 Scheduled and Automated Actions

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Server Actions|Server Actions]]
- [[#Scheduled Actions|Scheduled Actions]]
- [[#تعريف الـ Cron|تعريف الـ Cron]]
- [[#كتابة Cron Method|كتابة Cron Method]]
- [[#الـ Batch Processing|الـ Batch Processing]]
- [[#تشغيل الـ Cron يدويًا|تشغيل الـ Cron يدويًا]]
- [[#Automation Rules|Automation Rules]]
- [[#اختيار الأداة المناسبة|اختيار الأداة المناسبة]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

كل ما بُني حتى الآن يُنفَّذ استجابةً لفعل مستخدم: ضغط زر، أو حفظ Record. لكن بعض العمليات يجب أن تحدث دون أن يطلبها أحد: تذكير المرضى بمواعيد الغد كل مساء، وإلغاء المسودات التي لم تُؤكد ومضى وقتها، وإرسال رسائل البريد المتراكمة في الطابور كما ذكر الفصل 23.

يعرض هذا الفصل أداتين لذلك: **Scheduled Actions** التي تُنفذ كودًا في أوقات محددة، و**Automation Rules** التي تُنفذ إجراءً عند Event معين وتُعرَّف من الواجهة. ويعرض أيضًا الـ Server Actions التي تقوم عليها الأداتان.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يعرّف Scheduled Action في ملف بيانات يستدعي Method في Model.
2. يكتب Cron Method تعالج عددًا كبيرًا من الـ Records على دفعات، وتتحمل فشل بعضها.
3. يختبر الـ Cron يدويًا دون انتظار موعده.
4. يميز بين الحالات التي تحتاج Scheduled Action في الكود، والحالات التي تكفيها Automation Rule من الواجهة.

---

## Server Actions

الـ **Server Action** (`ir.actions.server`) هو Action يُنفذ عملية على الـ Server، كتحديث Record أو إرسال بريد أو تنفيذ كود Python. ويظهر في قائمة Actions في الشاشات مثل أي Action، ويستطيع المسؤول تعريفه من الواجهة.

وتقوم عليه الأداتان الأخريان في هذا الفصل: الـ Scheduled Action هو Server Action مع جدول زمني، والـ Automation Rule هي Server Action مع Event يطلقه. ولهذا يرث الـ Model المسمى `ir.cron` من `ir.actions.server` بالـ Delegation Inheritance الذي عرضه الفصل 22.

---

## Scheduled Actions

الـ **Scheduled Action**، ويُسمى أيضًا **Cron**، هو Server Action يُنفذه Odoo دوريًا بحسب جدول. ويعمل في الخلفية دون مستخدم في الواجهة، بـ Permissions مستخدم يُحدد في الـ Cron.

وفي الـ Development Environment، التي تعمل بعملية واحدة، يشغّل الـ Server الـ Crons في Threads داخلية. أما في Production بعدة Workers، فتعمل في عمليات مخصصة لها، وهو ما يضبطه الفصل 32. وتُسمى العملية أو الـ Thread التي تنفذ الـ Crons **Cron Worker**.

---

## تعريف الـ Cron

يُعرَّف الـ Cron بـ Record في ملف بيانات:

```xml
<odoo noupdate="1">
    <record id="ir_cron_appointment_reminder" model="ir.cron">
        <field name="name">Hospital: Appointment Reminders</field>
        <field name="model_id" ref="model_hospital_appointment"/>
        <field name="state">code</field>
        <field name="code">model._cron_send_reminders()</field>
        <field name="user_id" ref="base.user_root"/>
        <field name="interval_number">1</field>
        <field name="interval_type">days</field>
        <field name="nextcall" eval="(DateTime.now() + timedelta(days=1)).strftime('%Y-%m-%d 15:00:00')"/>
    </record>
</odoo>
```

| الـ Field | الوظيفة |
|---|---|
| `model_id` | الـ Model الذي يُتاح في الكود باسم `model` |
| ‏`state` و`code` | تنفيذ كود Python، والعرف أن يقتصر على استدعاء Method واحدة |
| `user_id` | المستخدم الذي يعمل الـ Cron بالـ Permissions الخاصة به |
| ‏`interval_number` و`interval_type` | التكرار: `minutes` أو `hours` أو `days` أو `weeks` أو `months` |
| `nextcall` | موعد التنفيذ التالي، بتوقيت UTC |
| `active` | تفعيل الـ Cron أو تعطيله |
| `priority` | الأولوية عند استحقاق عدة Crons معًا، والأصغر أولًا |

قرارات التعريف:

- **الكود استدعاء Method فقط:** يبقى المنطق في Python، حيث يمكن اختباره وتتبعه بالـ Debugger، ولا يتجاوز النص في ملف XML سطرًا واحدًا.
- **‏`noupdate="1"`:** يعدّل المسؤول توقيت الـ Cron ويعطله ويفعّله بحسب حاجة المؤسسة، فلا يصح أن يستعيد التحديث قيمه الأصلية، كما شرح الفصل 08.
- **‏`user_id`:** يعمل الـ Cron في المثال بالـ Superuser، لأن التذكيرات تشمل كل المواعيد في كل الشركات. وحين يكفي مستخدم بـ Permissions محدودة، فهو الأسلم.
- **‏`nextcall`:** يُكتب بتوقيت UTC، فالقيمة `15:00:00` في المثال تقابل السادسة مساء في منطقة زمنية متقدمة بثلاث ساعات.

---

## كتابة Cron Method

تختلف Method الـ Cron عن Methods الواجهة في أمور يجب مراعاتها:

- **لا مستخدم ينتظر النتيجة.** فلا معنى لرفع `UserError` لإظهار رسالة؛ الخطأ يُسجَّل في الـ Logs، ويُعد تنفيذ الـ Cron فاشلًا.
- **قد يُعالج Records كثيرة.** فتنفيذ كل العمل في Transaction واحدة يعني أن فشل Record واحد يلغي معالجة الكل، وأن الـ Cron قد يتجاوز الوقت المسموح له.
- **قد يتوقف في المنتصف.** فيُكتب ليكمل من حيث توقف في التنفيذ التالي، أي أن تكون معالجته **Idempotent**: تنفيذه مرتين لا يكرر أثره.

ويبدأ اسم الـ Method عرفًا بـ `_cron_`، وتبدأ بشرطة سفلية فلا يمكن استدعاؤها عبر الـ API، كما شرح الفصل 13.

---

## الـ Batch Processing

يوفر Odoo منذ الإصدار `saas-18.3` واجهة لمعالجة الـ Cron على دفعات، يبلّغ فيها الكود الـ Framework بتقدمه: الـ Method المسماة `_commit_progress` في `ir.cron`. ويحفظ كل استدعاء لها ما عولج حتى الآن بـ Commit، ويسجل عدد ما تبقى، فإذا انتهت الـ Method وبقيت Records، يعيد Odoo تشغيل الـ Cron لمعالجة الباقي. ويعرض الكود التالي النمط، ثم يعرض قسم [[#تطبيق على المستشفى|تطبيق على المستشفى]] موضعه في الـ Model.

```python
@api.model
def _cron_send_reminders(self, batch_size=100):
    domain = [
        ("state", "=", "confirmed"),
        ("reminder_sent", "=", False),
        ("start", ">=", "today +1d"),
        ("start", "<", "today +2d"),
    ]
    appointments = self.search(domain, limit=batch_size)
    remaining = len(appointments) if len(appointments) < batch_size else self.search_count(domain)
    self.env["ir.cron"]._commit_progress(remaining=remaining)

    template = self.env.ref("hospital.mail_template_appointment_reminder")
    for appointment in appointments:
        if appointment.patient_id.email:
            template.send_mail(appointment.id)
        appointment.reminder_sent = True
        self.env["ir.cron"]._commit_progress(1)
```

يتبع هذا الكود نمطًا مستخدمًا في الـ Modules القياسية، كترحيل القيود الآلي في `account`:

1. يبحث عن دفعة محدودة بـ `batch_size`.
2. يسجل العدد المتبقي الكلي بالـ Parameter `remaining`: إذا وُجد أقل من `batch_size` فهذه كل الـ Records المتبقية، وإلا يحسب `search_count` العدد الكلي.
3. يعالج كل Record، ويعلّمه معالجًا بـ `reminder_sent`، ثم يحفظ التقدم بـ `_commit_progress(1)`، أي Record واحد إضافي عولج.

والـ Field المسمى `reminder_sent` هو ما يجعل المعالجة Idempotent: يستبعد البحث المواعيد التي ذُكّر أصحابها، فإذا توقف الـ Cron وأُعيد، لا يتكرر التذكير.

> [!NOTE]
> إذا استُدعيت `_commit_progress` خارج تنفيذ الـ Cron، كاستدعائها من الـ Odoo Shell، فإنها تنفذ Commit فقط. ولذلك تُختبر الـ Method من الـ Shell بحذر، لأن تعديلاتها تُحفظ فعليًا.

---

## تشغيل الـ Cron يدويًا

لا يحتاج المطور إلى انتظار موعد الـ Cron لاختباره:

- من الواجهة (في الـ Developer Mode): **Settings ‣ Technical ‣ Automation ‣ Scheduled Actions**، ثم فتح الـ Cron والضغط على **Run Manually**.
- من الكود: استدعاء الـ Method مباشرة من الـ Odoo Shell، مع مراعاة الملاحظة السابقة.
- جدولة تنفيذ قريب، من الـ Odoo Shell مثلًا: `env.ref("hospital.ir_cron_appointment_reminder")._trigger()` ثم `env.cr.commit()`، فيُنفذ عند استيقاظ الـ Cron Worker التالي.

وتسجل الـ Logs بداية كل تنفيذ ونهايته، ويُسجل الفشل مع الـ Traceback. وإذا فشل الـ Cron خمس مرات متتالية على الأقل، ومضى على أول فشل منها أكثر من سبعة أيام، يعطله Odoo تلقائيًا، ويُعرف ذلك من الـ Fields المسماة `failure_count` و`first_failure_date`.

---

## Automation Rules

الـ **Automation Rule** قاعدة يعرّفها المستخدم من الواجهة، دون كود، تنفذ إجراءً عندما يقع Event على Record: إنشاؤه، أو تعديل Field فيه، أو بلوغ تاريخ فيه موعدًا محددًا. ويوفرها الـ Module المسمى `base_automation` في Community، كما ذكر الفصل 02.

ومن أمثلتها في المستشفى:

- عند إنشاء موعد بأولوية Urgent، يُرسل بريد إلى مدير القسم.
- بعد سبعة أيام من إنجاز الموعد، يُجدول نشاط "استطلاع رضا".

ويُثبَّت الـ Module من قائمة **Apps** باسم Automation Rules، فتظهر قائمته في الـ Developer Mode في **Settings ‣ Technical ‣ Automation ‣ Automation Rules**.

وتتيح هذه القواعد للمؤسسة تعديل سلوك النظام دون تطوير، وهو تطبيق مباشر لتقديم الـ Configuration على الـ Customization الذي قرره الفصل 01. ولذلك يسأل المطور قبل كتابة كود لإجراء تلقائي بسيط: هل تكفيه Automation Rule يستطيع المسؤول تعديلها بنفسه؟

---

## اختيار الأداة المناسبة

| الحالة | الأداة |
|---|---|
| إجراء دوري على مجموعة Records، بمنطق معقد أو بأعداد كبيرة | ‏Scheduled Action بـ Method في Python |
| إجراء يجب أن يحدث دائمًا مع Event في سير العمل، كجزء من قواعد النظام | منطق في Method الانتقال أو في `create` و`write` |
| إجراء بسيط تريد المؤسسة التحكم فيه وتعديله | ‏Automation Rule من الواجهة |
| إجراء يطلقه المستخدم من قائمة Actions | Server Action |

---

## تطبيق على المستشفى

### التذكير بالمواعيد

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافات)

```python
    reminder_sent = fields.Boolean(copy=False, readonly=True)

    @api.model
    def _cron_send_reminders(self, batch_size=100):
        if not self.env["ir.config_parameter"].sudo().get_bool("hospital.send_reminders"):
            return
        domain = [
            ("state", "=", "confirmed"),
            ("reminder_sent", "=", False),
            ("start", ">=", "today +1d"),
            ("start", "<", "today +2d"),
        ]
        appointments = self.search(domain, limit=batch_size)
        remaining = len(appointments) if len(appointments) < batch_size else self.search_count(domain)
        self.env["ir.cron"]._commit_progress(remaining=remaining)

        template = self.env.ref("hospital.mail_template_appointment_reminder")
        for appointment in appointments:
            if appointment.patient_id.email:
                template.send_mail(appointment.id)
            appointment.reminder_sent = True
            self.env["ir.cron"]._commit_progress(1)
```

يتحقق الـ Cron أولًا من الإعداد الذي بناه الفصل 22، فلا يرسل شيئًا إذا عطّل المسؤول التذكيرات من صفحة الإعدادات.

ويُضاف Template التذكير `mail_template_appointment_reminder` إلى ملف Templates البريد الذي بناه الفصل 23، بالبنية نفسها. ونصه الكامل في الحل المرجعي لـ [Project 6](Project%206%20-%20Billing%20and%20Access%20Control.md)، وفي الملف `code/hospital/data/hospital_mail_template_data.xml`.

> [!NOTE]
> تُحسب "today" في الـ Cron بحسب الـ Timezone لمستخدم الـ Cron. وإذا كان المستخدم هو الـ Superuser دون منطقة زمنية محددة، تُحسب بتوقيت UTC. ولذلك تُحدد الـ Timezone لمستخدم الـ Cron، أو يُستخدم مستخدم مخصص للعمليات الآلية تُضبط منطقته على منطقة المستشفى.

### إلغاء المسودات الفائتة

المواعيد التي بقيت مسودة ومضى وقتها لم تُؤكد أبدًا، فتُلغى آليًا كل ليلة، مع ملاحظة في الـ Chatter توضح السبب:

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافات)

```python
    @api.model
    def _cron_cancel_expired_drafts(self, batch_size=200):
        domain = [("state", "=", "draft"), ("end", "<", "now")]
        appointments = self.search(domain, limit=batch_size)
        remaining = len(appointments) if len(appointments) < batch_size else self.search_count(domain)
        self.env["ir.cron"]._commit_progress(remaining=remaining)

        appointments.action_cancel()
        for appointment in appointments:
            appointment.message_post(
                body=self.env._("Cancelled automatically: the appointment time passed while it was still a draft."),
                subtype_xmlid="mail.mt_note",
            )
        self.env["ir.cron"]._commit_progress(len(appointments))
```

يُلغي الكود الدفعة كلها باستدعاء واحد لـ `action_cancel`، الذي بناه الفصل 18 ويتحقق من الحالة. فتمر المسودات الفائتة بقواعد الانتقال نفسها التي تمر بها في الواجهة.

### ملف الـ Crons

**`custom-addons/hospital/data/hospital_cron_data.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo noupdate="1">
    <record id="ir_cron_appointment_reminder" model="ir.cron">
        <field name="name">Hospital: Appointment Reminders</field>
        <field name="model_id" ref="model_hospital_appointment"/>
        <field name="state">code</field>
        <field name="code">model._cron_send_reminders()</field>
        <field name="user_id" ref="base.user_root"/>
        <field name="interval_number">1</field>
        <field name="interval_type">days</field>
        <field name="nextcall" eval="(DateTime.now() + timedelta(days=1)).strftime('%Y-%m-%d 15:00:00')"/>
    </record>

    <record id="ir_cron_cancel_expired_drafts" model="ir.cron">
        <field name="name">Hospital: Cancel Expired Draft Appointments</field>
        <field name="model_id" ref="model_hospital_appointment"/>
        <field name="state">code</field>
        <field name="code">model._cron_cancel_expired_drafts()</field>
        <field name="user_id" ref="base.user_root"/>
        <field name="interval_number">1</field>
        <field name="interval_type">days</field>
        <field name="nextcall" eval="(DateTime.now() + timedelta(days=1)).strftime('%Y-%m-%d 21:00:00')"/>
    </record>
</odoo>
```

ويُضاف الملف إلى قائمة `data` في الـ Manifest بعد ملف Templates البريد. ولا يفرض XML هذا الترتيب، لأن الـ Crons لا تشير إلى الـ Template بـ `ref`، لكنه يطابق اعتماد الكود: Method الـ Cron تستخدم الـ Template عند التنفيذ.

---

## Summary

- الـ Server Action ينفذ عملية على الـ Server، وتقوم عليه الـ Scheduled Actions والـ Automation Rules.
- يُعرَّف الـ Cron في ملف بيانات بـ `noupdate`، ويقتصر الكود فيه على استدعاء Method تبدأ بـ `_cron_`.
- يعمل الـ Cron بـ Permissions `user_id`، و`nextcall` بتوقيت UTC.
- تُكتب Cron Method لتعالج دفعات، وتحفظ التقدم بـ `_commit_progress`، وتكون Idempotent بـ Field يعلّم ما عولج.
- يُختبر الـ Cron بـ Run Manually أو `_trigger`، ويُعطل تلقائيًا بعد فشل متكرر.
- الـ Automation Rules تتيح للمؤسسة إجراءات آلية بسيطة من الواجهة دون تطوير.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Server Action | ‏Action ينفذ عملية على الـ Server (`ir.actions.server`) |
| Scheduled Action / Cron | ‏Server Action يُنفذ دوريًا بحسب جدول (`ir.cron`) |
| `nextcall` | موعد التنفيذ التالي للـ Cron |
| Batch Processing | معالجة الـ Records على دفعات بدل دفعة واحدة |
| `_commit_progress` | ‏Method تحفظ تقدم الـ Cron وتسجل المتبقي |
| Idempotent | عملية لا يتكرر أثرها إذا نُفذت أكثر من مرة |
| Cron Worker | العملية التي تنفذ الـ Crons في الخلفية |
| Automation Rule | قاعدة تُعرَّف من الواجهة وتنفذ إجراءً عند Event |

---

## Review Questions

**1.** لماذا يقتصر الـ Field المسمى `code` في الـ Cron على `model._cron_send_reminders()` بدل كتابة المنطق كاملًا فيه؟

> [!success]- الإجابة
> لأن المنطق في Method بـ Python يمكن قراءته واختباره وتتبعه بالـ Debugger وتوسيعه بالـ Inheritance، بينما يصعب ذلك مع كود مكتوب نصًا في ملف XML ومخزن في الـ Database.

**2.** توقف الـ Cron الخاص بالتذكيرات بعد إرسال 60 تذكيرًا من 150 بسبب انقطاع الـ Server. ما الذي يحدث عند التنفيذ التالي؟ ولماذا؟

> [!success]- الإجابة
> يُكمل الـ 90 الباقية فقط. كل تذكير مُرسل حُفظ معه `reminder_sent = True` بـ `_commit_progress`، والبحث يستبعد ما عُلّم، فلا يتكرر إرسال التذكيرات السابقة.

**3.** لماذا لا يُرفع `UserError` في Cron Method لإبلاغ المستخدم بموعد لم يُرسل تذكيره لغياب البريد؟

> [!success]- الإجابة
> لأنه لا يوجد مستخدم في الواجهة ينتظر النتيجة، ورفع الـ Exception يُفشل تنفيذ الـ Cron ويلغي ما لم يُحفظ. الأنسب تجاوز الحالة، أو تسجيلها في الـ Logs، أو جدولة نشاط لموظف ليتصل بالمريض.

**4.** عدّل المسؤول موعد تنفيذ الـ Cron إلى الثامنة مساء، ثم حُدّث الـ Module. ما موعده بعد التحديث؟

> [!success]- الإجابة
> الثامنة مساء كما عدّله المسؤول، لأن الـ Cron معرّف في ملف بـ `noupdate="1"`، فلا يعيد التحديث كتابة قيمه.

**5.** تريد إدارة المستشفى إرسال بريد للمدير عند إنشاء أي موعد عاجل. هل يُبنى ذلك في الكود؟

> [!success]- الإجابة
> الأنسب Automation Rule من الواجهة، بشرط على الأولوية وإجراء إرسال بريد. فهو إجراء بسيط تريد الإدارة التحكم فيه، ويستطيع المسؤول تعديله أو إيقافه دون تطوير.

**6.** يُلغي `_cron_cancel_expired_drafts` المواعيد باستدعاء `action_cancel` بدل `write({"state": "cancelled"})`. ما الفائدة؟

> [!success]- الإجابة
> يمر الإلغاء الآلي بقواعد الانتقال نفسها التي يمر بها الإلغاء من الواجهة، وبأي منطق يضيفه Module آخر إلى `action_cancel` بالـ Inheritance. أما `write` المباشر فيتجاوز كل ذلك.

---

## Sources

- [Odoo 20 — Actions: Scheduled Actions and Writing Cron Functions](https://www.odoo.com/documentation/20.0/developer/reference/backend/actions.html)
- [Odoo 20 — `odoo/addons/base/models/ir_cron.py`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_cron.py)
- [Odoo 20 — `addons/account/models/account_move.py` (`_autopost_draft_entries`)](https://github.com/odoo/odoo/blob/20.0/addons/account/models/account_move.py)
- [Odoo 20 — Automation Rules (User Documentation)](https://www.odoo.com/documentation/20.0/applications/studio/automated_actions.html)
- [Odoo 20 — ORM Changelog](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm/changelog.html)

---

**Previous:** [25 Record Rules and Multi-Company](25%20Record%20Rules%20and%20Multi-Company.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 6 - Billing and Access Control](Project%206%20-%20Billing%20and%20Access%20Control.md)
