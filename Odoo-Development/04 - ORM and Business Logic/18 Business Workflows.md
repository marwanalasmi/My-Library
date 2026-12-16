---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 18 Business Workflows

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#State Machine|State Machine]]
- [[#Transition Methods|Transition Methods]]
- [[#Buttons|Buttons]]
- [[#Status Bar|Status Bar]]
- [[#Smart Buttons|Smart Buttons]]
- [[#Sequences|Sequences]]
- ‏[[#‏Overriding create وwrite|Overriding create وwrite]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

معظم الـ Records في نظام ERP تمر بمراحل: عرض السعر يصبح أمر بيع، ثم يُسلَّم، ثم يُفوتر. والموعد في نظام المستشفى يُحجز، ثم يُؤكَّد، ثم يُنجز أو يُلغى. ولا يُترك الانتقال بين هذه المراحل لتعديل حر في Field، بل يتم عبر أزرار تنفذ قواعد العمل الخاصة بكل انتقال.

يعرض هذا الفصل بناء سير العمل (Workflow) في Odoo: تمثيل المراحل في Field، وكتابة Methods الانتقال وقواعدها، وعرضها أزرارًا وشريط حالة في الواجهة. ثم يعرض أدوات مكملة: الـ Smart Buttons، والترقيم المتسلسل بالـ Sequences، وتعديل سلوك `create` و`write`.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يصمم سير عمل لـ Model بحالات وانتقالات محددة، ويمثله في Field من نوع Selection.
2. يكتب Methods الانتقال بقواعدها، ويرفع `UserError` عند الانتقال غير المسموح.
3. يعرض الانتقالات أزرارًا في الـ Form، ويتحكم في ظهورها بحسب الحالة والـ Permission.
4. يضيف Smart Button يعرض عددًا ويفتح الـ Records المرتبطة.
5. يولد أرقامًا مرجعية متسلسلة بـ Sequence، ويعدل `create` لتعيينها.

---

## State Machine

يُمثَّل سير العمل Model يسمى **State Machine**: مجموعة محدودة من الحالات، وانتقالات مسموحة بينها. ويُصمم قبل كتابة الكود:

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> confirmed: Confirm
    confirmed --> done: Mark as Done
    draft --> cancelled: Cancel
    confirmed --> cancelled: Cancel
    cancelled --> draft: Reset to Draft
    done --> [*]
```

*الشكل 18.1: سير عمل الموعد.*

| الانتقال | الشرط | من يملكه |
|---|---|---|
| Confirm | الموعد مسودة | موظف الاستقبال |
| Mark as Done | الموعد مؤكد | الطبيب |
| Cancel | الموعد مسودة أو مؤكد | موظف الاستقبال |
| Reset to Draft | الموعد ملغى | موظف الاستقبال |

ويُمثَّل في الـ Model بـ Field من نوع Selection اسمه `state`، وهو أحد الأسماء المحجوزة التي عرضها الفصل 09، بقيمة افتراضية هي الحالة الأولى. وقد عُرِّف هذا الـ Field للموعد منذ الفصل 12.

---

## Transition Methods

لكل انتقال Method تتحقق من شرطه ثم تغير الحالة. ويبدأ اسمها عرفًا بـ `action_`:

```python
from odoo.exceptions import UserError

def action_confirm(self):
    for appointment in self:
        if appointment.state != "draft":
            raise UserError(self.env._("Only draft appointments can be confirmed."))
    self.write({"state": "confirmed"})
```

تتحقق الـ Method من الشرط لكل الـ Records قبل تغيير أي منها. فإذا استُدعيت على عدة مواعيد أحدها ليس في حالة المسودة، لا يتغير أي منها. صحيح أن الـ Exception يلغي الـ Transaction كلها في الـ Request العادي، لكن الفحص المسبق يضمن ألا يبدأ التعديل أصلًا، فلا تعتمد سلامة البيانات على من يستدعي الـ Method. فإذا استدعاها كود آخر داخل `try` والتقط الـ Exception وأكمل، لن تبقى مواعيد مؤكدة وأخرى لم تتغير.

وفحص الحالة داخل الـ Method ضروري حتى لو كان الزر مخفيًا في الواجهة في الحالات الأخرى. فالـ Method عامة، يمكن استدعاؤها من الـ API، والإخفاء في الواجهة لا يمنع ذلك، كما سبق في الفصل 10.

---

## Buttons

تُعرض الانتقالات أزرارًا في الـ `<header>` الخاص بالـ Form:

```xml
<header>
    <button name="action_confirm" string="Confirm" type="object"
            class="btn-primary" invisible="state != 'draft'"/>
    <button name="action_done" string="Mark as Done" type="object"
            class="btn-primary" invisible="state != 'confirmed'"
            groups="hospital.group_hospital_doctor"/>
    <button name="action_cancel" string="Cancel" type="object"
            invisible="state not in ('draft', 'confirmed')"
            confirm="Cancel this appointment?"/>
</header>
```

| الـ Attribute | الوظيفة |
|---|---|
| `name` | الـ Method المستدعاة عند `type="object"`، أو الـ Action عند `type="action"` |
| `type="object"` | استدعاء Method في الـ Model على الـ Record الحالي |
| `type="action"` | تنفيذ Action، ويُكتب `name` بالصيغة `%(module.action_xml_id)d` |
| `invisible` | Expression يخفي الزر، ويُقيَّم على قيم الـ Record |
| `groups` | الـ Groups التي يظهر لها الزر |
| `confirm` | رسالة تأكيد تظهر قبل التنفيذ |
| `class="btn-primary"` | إبراز الزر بوصفه الإجراء الرئيسي في الحالة الحالية |

يحفظ الـ Web Client الـ Record قبل استدعاء الـ Method، فتعمل الـ Method دائمًا على بيانات محفوظة. وإذا أرجعت الـ Method Dictionary Action، ينفذه الـ Web Client، كأن يفتح شاشة أخرى.

### الـ Expressions في الـ Views

الـ Attributes `invisible` و`readonly` و`required` في الـ Views تقبل Python Expressions تُقيَّم على قيم الـ Record المعروض:

```xml
<field name="doctor_note" readonly="state in ('done', 'cancelled')"/>
<field name="patient_id" readonly="state != 'draft'"/>
```

> [!NOTE]
> كانت هذه الـ Attributes تُكتب في Odoo 16 وما قبله داخل Attribute واحدة اسمها `attrs` بصيغة Domain، وأُلغيت في Odoo 17 لصالح الـ Expressions المباشرة.

وكما ذكر الفصل 09، فإن `readonly` في الـ View تمنع التعديل من الواجهة فقط. فإذا كان منع تعديل الوصفة بعد إنجاز الموعد قاعدة ملزمة، يُضاف لها فحص في الـ Model نفسه.

---

## Status Bar

يعرض الـ Widget المسمى `statusbar` حالة الـ Record شريطًا في الـ Header:

```xml
<field name="state" widget="statusbar" statusbar_visible="draft,confirmed,done"/>
```

تحدد `statusbar_visible` الحالات التي تظهر دائمًا في الشريط، وتُخفى غيرها إلا عندما يكون الـ Record فيها. فالحالة `cancelled` لا تظهر إلا للمواعيد الملغاة. والشريط للعرض فقط افتراضيًا، فلا يغير المستخدم الحالة بالضغط عليه، بل بالأزرار التي تطبق قواعد الانتقال.

![Confirmed Appointment](../assets/screenshots/18-business-workflows-1.png)

*الشكل 18.2: موعد في حالة Confirmed، بأزراره وشريط حالته.*

---

## Smart Buttons

الـ **Smart Button** زر في أعلى الـ Sheet يعرض رقمًا ملخصًا، كعدد مواعيد المريض، ويفتح الـ Records المرتبطة عند الضغط عليه. ويوضع داخل `<sheet>` قبل أي Element آخر، في `div` بالـ Class المسمى `oe_button_box`:

```xml
<div class="oe_button_box" name="button_box">
    <button name="action_view_appointments" type="object"
            class="oe_stat_button" icon="calendar_today">
        <field name="appointment_count" widget="statinfo" string="Appointments"/>
    </button>
</div>
```

```python
def action_view_appointments(self):
    self.ensure_one()
    return {
        "type": "ir.actions.act_window",
        "name": self.env._("Appointments"),
        "res_model": "hospital.appointment",
        "view_mode": "list,form",
        "domain": [("patient_id", "=", self.id)],
        "context": {"default_patient_id": self.id},
    }
```

تُرجع الـ Method Dictionary يصف Window Action بالـ Fields نفسها التي عرضها الفصل 11، فيفتحه الـ Web Client. ويعرض الـ Widget المسمى `statinfo` قيمة `appointment_count`، وهو الـ Computed Field الذي عرّفه الفصل 16. ويقيد الـ `domain` القائمة بمواعيد المريض، ويجعل الـ `context` أي موعد يُنشأ منها مرتبطًا به تلقائيًا.

وتستخدم الأيقونات في Odoo 20 أسماء من مجموعة **Material Symbols**، مثل `calendar_today` و`group` و`show_chart`. وتعرض صفحة UI Icons في التوثيق الرسمي القائمة المتاحة.

---

## Sequences

تحتاج كثير من الـ Records إلى رقم مرجعي مقروء، مثل `APT/2026/0001`، بدل الـ ID الداخلي. ويوفر Odoo لذلك الـ Model المسمى `ir.sequence`، ويُعرَّف التسلسل بـ Record في ملف بيانات:

**`custom-addons/hospital/data/hospital_data.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo noupdate="1">
    <record id="seq_hospital_appointment" model="ir.sequence">
        <field name="name">Hospital Appointment</field>
        <field name="code">hospital.appointment</field>
        <field name="prefix">APT/%(year)s/</field>
        <field name="padding">4</field>
    </record>
</odoo>
```

| الـ Field | المحتوى |
|---|---|
| `code` | الـ ID الذي يُطلب به التسلسل من الكود |
| `prefix` / `suffix` | نص قبل الرقم وبعده، ويقبل Variables التاريخ |
| `padding` | عدد الخانات، تُكمَل بأصفار من اليسار |
| `number_increment` | مقدار الزيادة، والافتراضي `1` |

ومن Variables التاريخ المتاحة في `prefix`: `%(year)s` و`%(y)s` و`%(month)s` و`%(day)s`. وتحفظ الـ Attribute `noupdate="1"` الـ Record من إعادة الكتابة عند تحديث الـ Module، حتى لا يُعاد الترقيم إلى بدايته، كما شرح الفصل 08.

ويُطلب الرقم التالي في الكود:

```python
reference = self.env["ir.sequence"].next_by_code("hospital.appointment")
```

---

## ‏Overriding create وwrite

يتيح Odoo تعديل سلوك `create` و`write` في أي Model بإعادة تعريفهما واستدعاء النسخة الأصلية عبر `super()`. وهذا تطبيق مباشر للـ Inheritance في Python، وهو المتطلب الذي أكد عليه الفصل 00.

```python
@api.model_create_multi
def create(self, vals_list):
    for vals in vals_list:
        if vals.get("name", "New") == "New":
            vals["name"] = self.env["ir.sequence"].next_by_code("hospital.appointment") or "New"
    return super().create(vals_list)
```

قواعد تعديل `create` و`write`:

- **‏`@api.model_create_multi`** على `create`، لأنها تستقبل List من القيم كما عرض الفصل 13.
- **استدعاء `super()` وإرجاع نتيجته.** إغفال الاستدعاء يلغي الإنشاء نفسه وكل ما تضيفه Modules أخرى إلى هذه الـ Method.
- **تعديل القيم قبل `super()`، والعمل على الـ Records بعدها.** ما يحتاج إلى الـ Record نفسه، كمعرفه أو علاقاته، يُنفَّذ على الـ Recordset الذي يُرجعه `super()`.
- **عدم الاعتماد على وجود Key في القيم.** قد يُستدعى `create` بقيم جزئية، فيُستخدم `vals.get()` لا `vals[...]`.

ويُفضَّل دائمًا أبسط أداة تؤدي الغرض: القيمة الافتراضية أو الـ Computed Field قبل تعديل `create`. ويُلجأ إلى التعديل عندما يحتاج المنطق إلى ترتيب محدد أو إلى إنشاء Records أخرى.

---

## تطبيق على المستشفى

### الموعد

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافات)

```python
from odoo import api, fields, models
from odoo.exceptions import UserError


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ...

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("hospital.appointment") or "New"
        return super().create(vals_list)

    def action_confirm(self):
        if any(appointment.state != "draft" for appointment in self):
            raise UserError(self.env._("Only draft appointments can be confirmed."))
        self.write({"state": "confirmed"})

    def action_done(self):
        if any(appointment.state != "confirmed" for appointment in self):
            raise UserError(self.env._("Only confirmed appointments can be marked as done."))
        self.write({"state": "done"})

    def action_cancel(self):
        if any(appointment.state not in ("draft", "confirmed") for appointment in self):
            raise UserError(self.env._("Only draft or confirmed appointments can be cancelled."))
        self.write({"state": "cancelled"})

    def action_draft(self):
        if any(appointment.state != "cancelled" for appointment in self):
            raise UserError(self.env._("Only cancelled appointments can be reset to draft."))
        self.write({"state": "draft"})
```

إعادة الموعد الملغى إلى مسودة تغير `state`، وهو مذكور في Constraint التعارض الذي بناه الفصل 17، فيُفحص التعارض مرة أخرى. فإذا كان الطبيب قد حُجز في الوقت نفسه بعد الإلغاء، تُرفض الإعادة.

يُضاف الـ Header إلى Form الموعد، ويُجعل `state` غير قابل للتعديل المباشر:

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`** (داخل `<form>` قبل `<sheet>`)

```xml
<header>
    <button name="action_confirm" string="Confirm" type="object"
            class="btn-primary" invisible="state != 'draft'"/>
    <button name="action_done" string="Mark as Done" type="object"
            class="btn-primary" invisible="state != 'confirmed'"
            groups="hospital.group_hospital_doctor"/>
    <button name="action_cancel" string="Cancel" type="object"
            invisible="state not in ('draft', 'confirmed')"
            confirm="Cancel this appointment?"/>
    <button name="action_draft" string="Reset to Draft" type="object"
            invisible="state != 'cancelled'"/>
    <field name="state" widget="statusbar" statusbar_visible="draft,confirmed,done"/>
</header>
```

ويُحذف `state` من مجموعة الـ Fields في الـ Sheet، لأن الـ Status Bar يعرضه. وتُجعل بيانات الحجز للقراءة في غير حالة المسودة، والوصفة وملاحظات الطبيب للقراءة بعد الإنجاز أو الإلغاء، بإضافة الـ Attribute `readonly` إلى الـ Fields الموجودة في الـ Form:

```xml
<field name="patient_id" options="{'no_create': True}" readonly="state != 'draft'"/>
<field name="doctor_id" options="{'no_create': True}" readonly="state != 'draft'"/>
<field name="start" readonly="state != 'draft'"/>
<field name="duration" widget="float_time" readonly="state != 'draft'"/>
...
<field name="prescription_line_ids" readonly="state in ('done', 'cancelled')">
...
<field name="doctor_note" readonly="state in ('done', 'cancelled')"/>
```

### المريض

يُنشأ للمريض Contact تلقائيًا عند تسجيله، لحل المشكلة التي ذكرها الفصل 16: تعديل الهاتف والبريد في مريض ليس له Contact يضيع دون رسالة.

**‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافات)

```python
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("partner_id"):
                partner = self.env["res.partner"].create({"name": vals.get("name")})
                vals["partner_id"] = partner.id
        return super().create(vals_list)

    def action_view_appointments(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Appointments"),
            "res_model": "hospital.appointment",
            "view_mode": "list,form",
            "domain": [("patient_id", "=", self.id)],
            "context": {"default_patient_id": self.id},
        }
```

ويُنشأ الـ Contact بـ Permissions المستخدم الذي يسجل المريض. والمستخدم الداخلي في Odoo 20 يملك قراءة الـ Contacts فقط، ولهذا تضمّن Group موظف الاستقبال منذ الفصل 10 الـ Group المسمى `base.group_partner_manager`، الذي يمنح إنشاء الـ Contacts وتعديلها. فلا يحتاج الإنشاء إلى `sudo`، ويبقى مسجلًا باسم موظف الاستقبال في الـ Audit Trail.

ويُضاف Smart Button المواعيد إلى Form المريض في `custom-addons/hospital/views/hospital_patient_views.xml` كما في قسم Smart Buttons.

### الـ Manifest

**`custom-addons/hospital/__manifest__.py`**

يُضاف ملف البيانات بعد ملفات الـ Permissions وقبل الـ Views:

```python
"data": [
    "security/hospital_security.xml",
    "security/ir.access.csv",
    "data/hospital_data.xml",
    "views/hospital_patient_views.xml",
    # ...
],
```

---

## Summary

- يُصمم سير العمل State Machine بحالات وانتقالات محددة، ويُمثَّل بـ Field من نوع Selection اسمه `state`.
- لكل انتقال Method تتحقق من شرطه لكل الـ Records قبل تغيير أي منها، وترفع `UserError` عند المخالفة.
- تُعرض الانتقالات أزرارًا بـ `type="object"` في الـ Header، ويُتحكم في ظهورها بـ `invisible` و`groups`.
- إخفاء الزر لا يغني عن فحص الشرط في الـ Method، لأنها قابلة للاستدعاء من الـ API.
- الـ Attributes `invisible` و`readonly` و`required` في الـ Views تقبل Expressions على قيم الـ Record منذ Odoo 17.
- الـ Smart Button يعرض رقمًا ويستدعي Method تُرجع Window Action.
- الـ Sequence يولد أرقامًا مرجعية، ويُطلب بـ `next_by_code`.
- تعديل `create` و`write` يستدعي `super()` ويُرجع نتيجته دائمًا.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Workflow | تسلسل المراحل التي يمر بها الـ Record |
| State Machine | ‏Model من حالات محدودة وانتقالات مسموحة بينها |
| Transition Method | ‏Method تنقل الـ Record من حالة إلى أخرى وفق شرط |
| Object Button | زر يستدعي Method في الـ Model (`type="object"`) |
| Action Button | زر ينفذ Action (`type="action"`) |
| Status Bar | ‏Widget يعرض حالة الـ Record شريطًا في الـ Header |
| Smart Button | زر يعرض رقمًا ملخصًا ويفتح الـ Records المرتبطة |
| Sequence | مولد أرقام متسلسلة بصيغة محددة (`ir.sequence`) |
| Override | إعادة تعريف Method موروثة مع استدعاء الأصلية بـ `super()` |

---

## Review Questions

**1.** كتب مطور زر Confirm في الـ View بـ `invisible="state != 'draft'"`، ولم يضع أي فحص في الـ Method. ما الخطر؟

> [!success]- الإجابة
> يمكن استدعاء الـ Method عبر الـ API على موعد منتهٍ أو ملغى، فيعود مؤكدًا دون أي فحص. إخفاء الزر يوجه المستخدم في الواجهة فقط، والقاعدة يجب أن تُفحص في الـ Method.

**2.** لماذا تفحص Methods الانتقال كل الـ Records قبل استدعاء `write`، بدل فحص كل Record وتغييره داخل الـ Loop؟

> [!success]- الإجابة
> لتجنب الحالة الجزئية. إذا استُدعيت الـ Method على عدة Records أحدها لا يحقق الشرط، يُرفع الخطأ قبل تغيير أي Record. أما التغيير داخل الـ Loop فيجعل بعض الـ Records تتغير قبل الوصول إلى الـ Record المخالف، وإن ألغت الـ Transaction ذلك في النهاية، فإن الفحص المسبق أوضح في التعبير عن القاعدة.

**3.** ما الخطأ في تعديل `create` التالي؟

```python
@api.model_create_multi
def create(self, vals_list):
    for vals in vals_list:
        vals["name"] = self.env["ir.sequence"].next_by_code("hospital.appointment")
    super().create(vals_list)
```

> [!success]- الإجابة
> لا يُرجع نتيجة `super().create()`، فيُرجع `None` بدل الـ Records المنشأة، وتفشل كل الأكواد التي تستخدم القيمة المرجعة. ويستبدل أيضًا أي `name` مُمرَّر صراحةً، والأصح أن يُولد الرقم فقط عندما لا تُحدَّد قيمة.

**4.** لماذا يُعرَّف Record الـ Sequence في ملف بـ `noupdate="1"`؟

> [!success]- الإجابة
> لأن الـ Sequence يحفظ الرقم التالي في الـ Database. ولو أُعيدت كتابة الـ Record من الملف عند كل تحديث للـ Module، لعاد الترقيم إلى قيمته الأولى، فتتكرر الأرقام المرجعية.

**5.** اكتب تعريف زر في Form المريض يفتح الـ Action المسمى `hospital_appointment_action` مباشرة دون Method في Python.

> [!success]- الإجابة
> ```xml
> <button name="%(hospital.hospital_appointment_action)d" type="action"
>         string="All Appointments"/>
> ```

**6.** أُعيد موعد ملغى إلى مسودة، فظهرت رسالة بأن الطبيب لديه موعد متعارض. لماذا فُحص التعارض في هذه العملية؟

> [!success]- الإجابة
> لأن `action_draft` يغير `state`، وهو أحد الـ Fields المذكورة في `@api.constrains` الخاص بـ Constraint التعارض. والـ Constraint يتجاهل المواعيد الملغاة، فعند إعادة الموعد إلى مسودة يصبح مشمولًا بالفحص، ويتعارض مع أي موعد حُجز في وقته بعد الإلغاء.

---

## Sources

- [Odoo 20 — Server Framework 101: Ready For Some Action?](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/09_actions.html)
- [Odoo 20 — View Architectures: Form](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html)
- [Odoo 20 — UI Icons](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/icons.html)
- [Odoo 20 — `odoo/addons/base/models/ir_sequence.py`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/models/ir_sequence.py)

---

**Previous:** [17 Constraints](17%20Constraints.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 4 - Appointment Lifecycle](Project%204%20-%20Appointment%20Lifecycle.md)
