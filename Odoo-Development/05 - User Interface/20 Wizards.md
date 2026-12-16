---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 5
kind: chapter
status: complete
---
# 20 Wizards

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Wizard|Wizard]]
- [[#TransientModel|TransientModel]]
- [[#فتح الـ Wizard|فتح الـ Wizard]]
- [[#الوصول إلى الـ Records المحددة|الوصول إلى الـ Records المحددة]]
- [[#Wizard View|Wizard View]]
- [[#ما يُرجعه زر التنفيذ|ما يُرجعه زر التنفيذ]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

بعض العمليات تحتاج إلى مدخلات لا مكان لها في الـ Record نفسه. فإلغاء موعد قد يتطلب سبب الإلغاء، وإعادة جدولة مواعيد طبيب غائب تتطلب تحديد الطبيب البديل أو عدد الأيام التي تُؤجَّل بها. هذه المدخلات تُستخدم لتنفيذ العملية ثم لا حاجة لحفظها في Model دائم.

يعرض هذا الفصل الـ **Wizard**: نافذة منبثقة تجمع هذه المدخلات وتنفذ العملية، مبنية على Model مؤقت. ويبني في نهايته Wizard لإعادة جدولة عدة مواعيد دفعة واحدة.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يحدد الحالات التي تحتاج Wizard بدل Field أو زر في الـ Form.
2. يعرّف `TransientModel` ويشرح دورة حياة بياناته.
3. يفتح الـ Wizard من زر أو من قائمة Actions في الـ List.
4. يقرأ الـ Records التي فُتح منها الـ Wizard عبر الـ Context.
5. يكتب منطق التنفيذ ويحدد ما يُعرض للمستخدم بعده.

---

## Wizard

الـ Wizard في Odoo ليس مفهومًا مستقلًا في الـ Framework، بل تركيب من أدوات سبق عرضها:

| الـ Component | الأداة |
|---|---|
| البيانات المؤقتة | `TransientModel` |
| النافذة | ‏Form View بـ `<footer>` للأزرار |
| الفتح | ‏Window Action بـ `target="new"` |
| التنفيذ | ‏Method يستدعيها زر `type="object"` |

ويُستخدم الـ Wizard عندما تحتاج العملية إلى:

- **مدخلات لا تُحفظ في الـ Record:** كسبب الإلغاء إن لم يكن مطلوبًا حفظه، أو عدد أيام التأجيل.
- **العمل على عدة Records بمدخلات مشتركة:** كإعادة جدولة كل المواعيد المحددة إلى طبيب واحد.
- **تأكيد يعرض معلومات قبل التنفيذ:** كعدد الـ Records التي ستتأثر وتحذير بأثر العملية.

---

## TransientModel

الـ **TransientModel** نوع من الـ Models عرضه الفصل 09 باختصار. وله Table في الـ Database كأي Model، لكن الـ Records فيه مؤقتة:

- تُحذف تلقائيًا بعملية تنظيف دورية بعد مدة يحددها خيار إعداد الـ Server المسمى `transient_age_limit`، وقيمته الافتراضية ساعة واحدة.
- تُستخدم لـ Session عمل واحدة، فلا يُعتمد عليها لحفظ أي بيان.

```python
from odoo import fields, models


class HospitalAppointmentReschedule(models.TransientModel):
    _name = "hospital.appointment.reschedule"
    _description = "Reschedule Appointments"

    shift_days = fields.Integer(string="Postpone by (days)")
```

وتحتاج الـ TransientModels إلى Permissions وصول كبقية الـ Models، فيُضاف لها Access Record للـ Groups التي تستخدمها.

ويستطيع الـ TransientModel الإشارة إلى Models دائمة بـ Many2one وMany2many. أما العكس، أي Many2one من Model دائم إلى TransientModel، فلا يُستخدم، لأن الـ Record المؤقت سيُحذف.

---

## فتح الـ Wizard

يُفتح الـ Wizard بـ Window Action تفتح الـ Form في نافذة منبثقة:

```xml
<record id="hospital_appointment_reschedule_action" model="ir.actions.act_window">
    <field name="name">Reschedule</field>
    <field name="res_model">hospital.appointment.reschedule</field>
    <field name="view_mode">form</field>
    <field name="target">new</field>
    <field name="binding_model_id" ref="model_hospital_appointment"/>
    <field name="binding_view_types">list,form</field>
</record>
```

| الـ Field | الأثر |
|---|---|
| `target="new"` | فتح الـ Action في نافذة منبثقة بدل الشاشة الرئيسية |
| `binding_model_id` | إضافة الـ Action إلى قائمة **Actions** في شاشات هذا الـ Model |
| `binding_view_types` | الـ Views التي يظهر فيها الـ Action في قائمة Actions |

الـ External ID المسمى `model_hospital_appointment` يُنشئه Odoo تلقائيًا لكل Model في الـ Module الذي عرّفه، بالصيغة `model_` متبوعة باسم الـ Model بشرطات سفلية.

وبالـ Binding يظهر الخيار **Reschedule** في قائمة Actions عند تحديد مواعيد في الـ List، أو عند فتح موعد. ويمكن أيضًا فتحه من زر في الـ Form:

```xml
<button name="%(hospital.hospital_appointment_reschedule_action)d" type="action"
        string="Reschedule" invisible="state not in ('draft', 'confirmed')"/>
```

---

## الوصول إلى الـ Records المحددة

عند فتح الـ Wizard من قائمة Actions أو من زر، يضيف الـ Web Client إلى الـ Context الـ Keys التي ذكرها الفصل 15:

| الـ Key | المحتوى |
|---|---|
| `active_model` | اسم الـ Model الذي فُتح منه الـ Wizard |
| `active_id` | معرّف الـ Record الحالي |
| `active_ids` | IDs كل الـ Records المحددة |

ويُقرأ منها الـ Records بقيمة افتراضية على Many2many في الـ Wizard:

```python
appointment_ids = fields.Many2many(
    "hospital.appointment",
    default=lambda self: self.env.context.get("active_ids"),
)
```

بهذا يحمل الـ Wizard عند فتحه المواعيد المحددة، ويمكن عرضها في النافذة ليراجعها المستخدم قبل التنفيذ.

> [!IMPORTANT]
> الـ `active_ids` قيم في الـ Context يمكن أن يرسلها أي Request، لا الواجهة وحدها. ولذلك لا يفترض منطق الـ Wizard أنها صحيحة أو أنها من الـ Model المتوقع. والقراءة عبر الـ Many2many تحمي من ذلك جزئيًا: فالـ Records تُقرأ من `hospital.appointment` وتخضع لـ Permissions المستخدم. ويبقى على منطق التنفيذ أن يتحقق من حالة كل Record.

---

## Wizard View

الـ Form View الخاص بالـ Wizard هو Form View عادي، والفرق أن أزراره توضع في `<footer>`، فتظهر أسفل النافذة المنبثقة:

```xml
<form>
    <group>
        <field name="new_doctor_id"/>
        <field name="shift_days"/>
    </group>
    <footer>
        <button name="action_apply" string="Apply" type="object" class="btn-primary"/>
        <button special="cancel"/>
    </footer>
</form>
```

يغلق الزر `special="cancel"` النافذة دون تنفيذ، ويحمل عنوان Cancel الافتراضي. ولا يحتاج الـ Wizard إلى `<sheet>`، فالنافذة المنبثقة تعرض المحتوى مباشرة.

---

## ما يُرجعه زر التنفيذ

بعد تنفيذ الـ Method، يقرر ما تُرجعه ما يحدث في الواجهة:

| القيمة المرجعة | الأثر |
|---|---|
| ‏`None` أو `True` | إغلاق النافذة وتحديث الشاشة الخلفية |
| Dictionary Window Action | فتح شاشة أخرى، كقائمة الـ Records المعدلة |
| `{"type": "ir.actions.act_window_close"}` | إغلاق النافذة صراحة |
| Dictionary Action بـ `target="new"` | فتح نافذة منبثقة أخرى، كخطوة ثانية في الـ Wizard |

---

## تطبيق على المستشفى

يبني هذا القسم Wizard لإعادة جدولة عدة مواعيد: إذا غاب طبيب، يحدد موظف الاستقبال مواعيده، ويختار طبيبًا بديلًا أو عدد أيام للتأجيل، أو الأمرين معًا.

**`custom-addons/hospital/wizard/hospital_appointment_reschedule.py`**

```python
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class HospitalAppointmentReschedule(models.TransientModel):
    _name = "hospital.appointment.reschedule"
    _description = "Reschedule Appointments"

    appointment_ids = fields.Many2many(
        "hospital.appointment",
        string="Appointments",
        default=lambda self: self.env.context.get("active_ids"),
    )
    new_doctor_id = fields.Many2one("hospital.doctor", string="New Doctor")
    shift_days = fields.Integer(string="Postpone by (days)")
    appointment_count = fields.Integer(compute="_compute_appointment_count")

    @api.depends("appointment_ids")
    def _compute_appointment_count(self):
        for wizard in self:
            wizard.appointment_count = len(wizard.appointment_ids)

    def action_apply(self):
        self.ensure_one()
        if not self.new_doctor_id and not self.shift_days:
            raise UserError(self.env._("Choose a new doctor or a number of days to postpone."))
        appointments = self.appointment_ids
        if not appointments:
            raise UserError(self.env._("No appointment selected."))
        if any(appointment.state not in ("draft", "confirmed") for appointment in appointments):
            raise UserError(self.env._("Only draft or confirmed appointments can be rescheduled."))

        for appointment in appointments:
            vals = {}
            if self.new_doctor_id:
                vals["doctor_id"] = self.new_doctor_id.id
            if self.shift_days:
                vals["start"] = appointment.start + timedelta(days=self.shift_days)
            appointment.write(vals)

        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Rescheduled Appointments"),
            "res_model": "hospital.appointment",
            "view_mode": "list,form",
            "domain": [("id", "in", appointments.ids)],
        }
```

قرارات التصميم:

- **الفحص قبل التعديل:** تتحقق الـ Method من الحالة لكل المواعيد قبل تغيير أي منها، كما في Methods الانتقال في الفصل 18.
- **‏`write` لكل موعد:** القيمة الجديدة لـ `start` تختلف من موعد إلى آخر، فلا يصلح `write` واحد على كل الـ Recordset. وكل `write` يمر بـ Constraint التعارض، فإذا كان للطبيب البديل موعد في الوقت نفسه، يُرفض التنفيذ كله وتُلغى التعديلات السابقة في الـ Transaction.
- **العودة إلى المواعيد المعدلة:** يعرض الـ Action المرجع المواعيد بعد التعديل، ليراجعها موظف الاستقبال.

**`custom-addons/hospital/wizard/hospital_appointment_reschedule_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital_appointment_reschedule_view_form" model="ir.ui.view">
        <field name="name">hospital.appointment.reschedule.form</field>
        <field name="model">hospital.appointment.reschedule</field>
        <field name="arch" type="xml">
            <form>
                <p>
                    <field name="appointment_count" readonly="1" class="fw-bold"/> appointment(s) will be rescheduled.
                </p>
                <group>
                    <field name="new_doctor_id" options="{'no_create': True}"/>
                    <field name="shift_days"/>
                </group>
                <field name="appointment_ids" readonly="1">
                    <list>
                        <field name="name"/>
                        <field name="start"/>
                        <field name="patient_id"/>
                        <field name="doctor_id"/>
                    </list>
                </field>
                <footer>
                    <button name="action_apply" string="Apply" type="object" class="btn-primary"/>
                    <button special="cancel"/>
                </footer>
            </form>
        </field>
    </record>

    <record id="hospital_appointment_reschedule_action" model="ir.actions.act_window">
        <field name="name">Reschedule</field>
        <field name="res_model">hospital.appointment.reschedule</field>
        <field name="view_mode">form</field>
        <field name="target">new</field>
        <field name="binding_model_id" ref="model_hospital_appointment"/>
        <field name="binding_view_types">list,form</field>
    </record>
</odoo>
```

**`custom-addons/hospital/wizard/__init__.py`**

```python
from . import hospital_appointment_reschedule
```

**`custom-addons/hospital/__init__.py`**

```python
from . import models
from . import wizard
```

**‏`custom-addons/hospital/security/ir.access.csv`** (الأسطر الجديدة)

```csv
access_hospital_appointment_reschedule_receptionist,hospital.appointment.reschedule receptionist,hospital.appointment.reschedule,hospital.group_hospital_receptionist,crud,
```

يكفي Group موظف الاستقبال، لأن المدير يتضمنه.

ويُضاف زر Reschedule إلى `<header>` في Form View المواعيد، بعد زر Mark as Done:

**`custom-addons/hospital/views/hospital_appointment_views.xml`**

```xml
<button name="%(hospital.hospital_appointment_reschedule_action)d" type="action"
        string="Reschedule" invisible="state not in ('draft', 'confirmed')"
        groups="hospital.group_hospital_receptionist"/>
```

ولأن الزر يشير إلى الـ Action بـ External ID، يجب أن يُحمَّل ملف الـ Wizard قبل ملف Views المواعيد، وإلا فشل تثبيت الـ Module لأن الـ External ID غير موجود بعد. ولذلك يُضاف إلى `data` في الـ Manifest قبل `views/hospital_appointment_views.xml` مباشرة:

**`custom-addons/hospital/__manifest__.py`**

```python
"wizard/hospital_appointment_reschedule_views.xml",
"views/hospital_appointment_views.xml",
```

![Reschedule Wizard](../assets/screenshots/20-wizards-1.png)

*الشكل 20.1: الـ Wizard المسمى Reschedule لثلاثة مواعيد.*

---

## Summary

- الـ Wizard نافذة منبثقة تجمع مدخلات مؤقتة وتنفذ عملية، مبنية على `TransientModel` وForm وAction بـ `target="new"`.
- Records الـ `TransientModel` تُحذف تلقائيًا، وتحتاج إلى Permissions وصول كبقية الـ Models.
- يظهر الـ Wizard في قائمة Actions بالـ Field المسمى `binding_model_id`، ويُفتح من زر بـ `type="action"`.
- تُقرأ الـ Records المحددة من `active_ids` في الـ Context، ولا يُفترض أنها صحيحة دون تحقق.
- أزرار الـ Wizard في `<footer>`، و`special="cancel"` يغلقه دون تنفيذ.
- ما تُرجعه Method التنفيذ يحدد ما يحدث بعدها: إغلاق النافذة أو فتح شاشة أخرى.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Wizard | نافذة منبثقة تجمع مدخلات وتنفذ عملية |
| TransientModel | ‏Model لبيانات مؤقتة تُحذف تلقائيًا |
| `target="new"` | فتح الـ Action في نافذة منبثقة |
| Binding | ربط Action بـ Model ليظهر في قائمة Actions الخاصة به |
| `active_ids` | IDs الـ Records التي فُتح منها الـ Action |
| Footer | منطقة الأزرار أسفل النافذة المنبثقة |
| `special="cancel"` | زر يغلق النافذة دون تنفيذ |

---

## Review Questions

**1.** أيهما أنسب لكل حالة: Field في الـ Model، أم Wizard؟ (أ) سبب إلغاء الموعد إذا كانت الإدارة تريد تقريرًا بأسباب الإلغاء، (ب) عدد الأيام التي تُؤجَّل بها مجموعة مواعيد.

> [!success]- الإجابة
> - أ) Field في الموعد، لأن البيان يجب أن يُحفظ ويُحلَّل لاحقًا. ويمكن أن يجمعه Wizard عند الإلغاء ويكتبه في الـ Field.
> - ب) Wizard، لأن عدد الأيام مدخل لعملية واحدة ولا حاجة لحفظه.

**2.** لماذا لا يُعرَّف Many2one في الموعد يشير إلى `hospital.appointment.reschedule`؟

> [!success]- الإجابة
> لأن Records الـ TransientModel تُحذف تلقائيًا بعد فترة قصيرة، فيصبح الرابط مشيرًا إلى Record غير موجود. الـ TransientModel يشير إلى الـ Models الدائمة، لا العكس.

**3.** فتح موظف استقبال الـ Wizard على خمسة مواعيد، واختار طبيبًا بديلًا له موعد متعارض مع الموعد الرابع. ما حالة المواعيد الثلاثة الأولى بعد ظهور رسالة الخطأ؟

> [!success]- الإجابة
> لم تتغير. Constraint التعارض يرفع `ValidationError` عند الموعد الرابع، فتُلغى الـ Transaction كلها، بما فيها تعديلات المواعيد الثلاثة الأولى.

**4.** ظهر الـ Wizard في قائمة Actions في الـ List، لكن ليس في الـ Kanban. ما الـ Field الذي يحدد ذلك؟

> [!success]- الإجابة
> ‏`binding_view_types`، وقيمته `list,form`. ولإظهاره في الـ Kanban تُضاف `kanban` إلى القيمة.

**5.** ضغط مستخدم زر Reschedule، فظهرت فور فتح الـ Wizard رسالة بأنه لا يُسمح له بإنشاء Records `hospital.appointment.reschedule`. ما الناقص؟ ولماذا ظهرت الرسالة قبل الضغط على Apply؟

> [!success]- الإجابة
> ‏Access Record للـ TransientModel. يحتاج الـ Wizard إلى Permission وصول لـ Group المستخدم، كأي Model آخر. وتظهر الرسالة عند الفتح لأن الواجهة تطلب من الـ Server تجهيز Record جديد بقيمه الافتراضية (الـ Onchange الأول)، وهذا يتطلب Permission الإنشاء.

**6.** لماذا تُطبق Method التنفيذ `write` على كل موعد على حدة، بدل استدعاء واحد على كل الـ Recordset؟

> [!success]- الإجابة
> لأن قيمة `start` الجديدة تُحسب من وقت كل موعد بإضافة عدد الأيام، فتختلف من موعد إلى آخر. والـ `write` الواحد يعيّن القيم نفسها لكل الـ Records، فلا يصلح هنا إلا لتغيير الطبيب وحده.

---

## Sources

- [Odoo 20 — Actions: Window Actions](https://www.odoo.com/documentation/20.0/developer/reference/backend/actions.html)
- [Odoo 20 — ORM API: Transient Models](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — `addons/sale/wizard/mass_cancel_orders.py`](https://github.com/odoo/odoo/blob/20.0/addons/sale/wizard/mass_cancel_orders.py)
- [Odoo 20 — `odoo/orm/models_transient.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/models_transient.py)

---

**Previous:** [19 Advanced Views](19%20Advanced%20Views.md) · [Syllabus](../SYLLABUS.md) · **Next:** [21 QWeb and PDF Reports](21%20QWeb%20and%20PDF%20Reports.md)
