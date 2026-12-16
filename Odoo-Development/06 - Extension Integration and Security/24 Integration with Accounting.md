---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: chapter
status: complete
---
# 24 Integration with Accounting

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Integration Module|Integration Module]]
- [[#Model الفاتورة في Odoo|Model الفاتورة في Odoo]]
- [[#ما يبقى في Accounting وما يُبنى في الـ Module|ما يبقى في Accounting وما يُبنى في الـ Module]]
- [[#الـ Module المسمى hospital_account|الـ Module المسمى hospital_account]]
- [[#سعر الكشف|سعر الكشف]]
- [[#إنشاء الفاتورة|إنشاء الفاتورة]]
- [[#حالة الدفع|حالة الدفع]]
- [[#الـ Permissions|الـ Permissions]]
- [[#الواجهة|الواجهة]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

صنّف Project 1 متطلب الفوترة بأنه Configuration مع Customization محدود: إصدار الفواتير وتسجيل المدفوعات والضرائب كلها من وظائف Accounting القياسية، والجزء الذي يحتاج تطويرًا هو ربط الموعد بالفاتورة. ويطبق هذا الفصل ذلك القرار.

ويعرض الفصل نمطًا معماريًا متكررًا في Odoo: **Integration Module**، وهو Module صغير يربط بين Modules مستقلة، فيبقى كل منهما قابلًا للتثبيت دون الآخر. ثم يبني به ربط المواعيد بالفواتير.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يقرر متى يُفصل التكامل مع Module قياسي في Integration Module مستقل.
2. يصف بنية الفاتورة في Odoo والـ Fields الأساسية لإنشائها من الكود.
3. يُنشئ فاتورة من Record مخصص ويربطها به.
4. يعرض حالة الدفع من الفاتورة في الـ Record المخصص دون تكرار البيانات.
5. يحدد الـ Permissions المحاسبية اللازمة لمستخدمي الـ Custom Module.

---

## Integration Module

لو أضيف `account` إلى `depends` في `hospital` مباشرة، لأصبح تثبيت نظام المستشفى يتطلب تثبيت Accounting دائمًا، حتى في عيادة تستخدم نظامًا محاسبيًا آخر. ويتجنب Odoo ذلك بفصل التكامل في Module ثالث:

```mermaid
graph BT
    H["hospital"] --> B["base, mail"]
    A["account"] --> B
    HA["hospital_account"] --> H
    HA --> A
```

*الشكل 24.1: الـ Integration Module يعتمد على الـ Modules التي يربطها.*

ويتبع هذا النمط عشرات الـ Modules القياسية: `sale_stock` يربط المبيعات بالمخزون، و`project_account` يربط المشاريع بالمحاسبة. وتُعلَّم هذه الـ Modules عادة بـ `auto_install: True` في الـ Manifest، فتُثبَّت تلقائيًا عند تثبيت الـ Modules التي تربطها، كما شرح الفصل 07.

---

## Model الفاتورة في Odoo

تُخزَّن الفاتورة في Odoo في الـ Model المسمى `account.move`، وهو الـ Model نفسه الذي يُخزّن كل القيود المحاسبية. ويحدد نوع الـ Record الـ Field المسمى `move_type`:

| `move_type` | المعنى |
|---|---|
| `entry` | قيد يومية |
| `out_invoice` | فاتورة عميل |
| `out_refund` | إشعار دائن لعميل |
| `in_invoice` | فاتورة مورد |
| `in_refund` | إشعار دائن من مورد |

وأسطر الفاتورة في `account.move.line`، ويُعرض منها أسطر المنتجات والخدمات في الـ Field المسمى `invoice_line_ids`. أما أسطر الضرائب والحسابات المدينة فيولدها Odoo تلقائيًا من أسطر المنتجات، فلا يكتبها الكود.

| الـ Field | المحتوى |
|---|---|
| `partner_id` | العميل |
| `invoice_date` | تاريخ الفاتورة |
| `invoice_origin` | مرجع المستند الذي صدرت منه الفاتورة |
| `invoice_line_ids` | أسطر المنتجات والخدمات |
| `state` | ‏`draft` أو `posted` أو `cancel` |
| `payment_state` | حالة الدفع: `not_paid` و`partial` و`in_payment` و`paid` وغيرها |
| `amount_total` | الإجمالي شاملًا الضرائب |

ولكل سطر `product_id` و`quantity` و`price_unit` و`tax_ids`. وإذا حُدد المنتج وحده، يملأ Odoo بقية القيم منه: الوصف، والسعر، والضرائب، والحساب المحاسبي.

---

## ما يبقى في Accounting وما يُبنى في الـ Module

| المسؤولية | المكان |
|---|---|
| سعر الكشف | منتج من نوع Service في Accounting، بسعره وضريبته |
| الضرائب | إعدادات Accounting، كما صنّفه Project 1 Configuration |
| حساب الإجمالي والضرائب وأسطرها | `account.move` |
| ترحيل الفاتورة وتسجيل الدفع | واجهة Accounting، بمستخدمين لهم الـ Permission الخاصة بها |
| ربط الموعد بالفاتورة | `hospital_account` |
| إنشاء الفاتورة من الموعد | `hospital_account` |
| عرض حالة الدفع في الموعد | `hospital_account` |

لا يحسب الـ Custom Module أي مبلغ أو ضريبة. فالمحاسبة نظام دقيق، ويعني الحساب خارجها تكرار منطق موجود، مع خطر أن يختلف الحسابان.

---

## الـ Module المسمى hospital_account

**`custom-addons/hospital_account/__manifest__.py`**

```python
{
    "name": "Hospital Invoicing",
    "summary": "Invoice hospital appointments with Odoo Accounting",
    "version": "20.0.1.0.0",
    "category": "Services",
    "author": "Your Name",
    "website": "https://github.com/your-account/odoo-hospital",
    "license": "LGPL-3",
    "depends": ["hospital", "account"],
    "data": [
        "security/hospital_account_security.xml",
        "views/hospital_doctor_views.xml",
        "views/hospital_appointment_views.xml",
    ],
    "auto_install": True,
}
```

وبنيته:

```text
hospital_account/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── hospital_doctor.py
│   └── hospital_appointment.py
├── security/
│   └── hospital_account_security.xml
└── views/
    ├── hospital_doctor_views.xml
    └── hospital_appointment_views.xml
```

ويستورد ملفا `__init__.py` الـ Models كما في `hospital`:

**`custom-addons/hospital_account/__init__.py`**

```python
from . import models
```

**`custom-addons/hospital_account/models/__init__.py`**

```python
from . import hospital_doctor
from . import hospital_appointment
```

يوسّع الـ Module الـ Models المسماة `hospital.doctor` و`hospital.appointment` بالـ Extension الذي عرضه الفصل 22، مع أنهما معرّفان في Custom Module آخر. فالآلية واحدة سواء كان الـ Model الموسَّع قياسيًا أم مخصصًا.

---

## سعر الكشف

يُحدد لكل طبيب المنتج الذي تُصدر به فاتورة الكشف عنده، وهو منتج من نوع Service يُعرَّف في Accounting بسعره وضرائبه:

**`custom-addons/hospital_account/models/hospital_doctor.py`**

```python
from odoo import fields, models


class HospitalDoctor(models.Model):
    _inherit = "hospital.doctor"

    consultation_product_id = fields.Many2one(
        "product.product",
        string="Consultation Product",
        domain="[('type', '=', 'service')]",
        help="Service used to invoice this doctor's appointments.",
    )
```

يتيح هذا التصميم للمستشفى أن يحدد أسعارًا مختلفة لكل طبيب أو تخصص، بإنشاء منتج لكل فئة سعرية، وأن يعدل الأسعار والضرائب من Accounting دون تعديل الكود.

---

## إنشاء الفاتورة

**`custom-addons/hospital_account/models/hospital_appointment.py`**

```python
from odoo import fields, models
from odoo.exceptions import UserError
from odoo.fields import Command


class HospitalAppointment(models.Model):
    _inherit = "hospital.appointment"

    invoice_id = fields.Many2one("account.move", string="Invoice", readonly=True, copy=False)
    payment_state = fields.Selection(related="invoice_id.payment_state", string="Payment Status")

    def action_create_invoice(self):
        for appointment in self:
            if appointment.state != "done":
                raise UserError(self.env._("Only completed appointments can be invoiced."))
            if appointment.invoice_id:
                raise UserError(self.env._("%s is already invoiced.", appointment.name))
            if not appointment.doctor_id.consultation_product_id:
                raise UserError(self.env._(
                    "Set a consultation product on %s before invoicing.", appointment.doctor_id.name,
                ))

        invoices = self.env["account.move"].create([
            appointment._prepare_invoice_values() for appointment in self
        ])
        for appointment, invoice in zip(self, invoices):
            appointment.invoice_id = invoice
        return self._action_view_invoices(invoices)

    def _prepare_invoice_values(self):
        self.ensure_one()
        return {
            "move_type": "out_invoice",
            "partner_id": self.patient_id.partner_id.id,
            "invoice_date": fields.Date.context_today(self),
            "invoice_origin": self.name,
            "invoice_line_ids": [
                Command.create({
                    "product_id": self.doctor_id.consultation_product_id.id,
                    "quantity": 1,
                }),
            ],
        }

    def _action_view_invoices(self, invoices):
        action = {
            "type": "ir.actions.act_window",
            "res_model": "account.move",
            "name": self.env._("Invoices"),
        }
        if len(invoices) == 1:
            action.update({"view_mode": "form", "res_id": invoices.id})
        else:
            action.update({"view_mode": "list,form", "domain": [("id", "in", invoices.ids)]})
        return action
```

قرارات التصميم:

- **فصل بناء القيم في `_prepare_invoice_values`:** يتيح لأي Module آخر توسيع قيم الفاتورة بالـ Override، كإضافة سطر لتحليل مخبري، دون إعادة كتابة منطق الإنشاء. وهذا نمط شائع في الـ Modules القياسية، كـ `_prepare_invoice` في المبيعات.
- **إنشاء كل الفواتير باستدعاء واحد:** يمرر `create` List قيم، فيُنشئ فواتير عدة مواعيد معًا، كما أوصى الفصل 13.
- **الفحص قبل الإنشاء:** لا تُنشأ أي فاتورة إذا كان أحد المواعيد غير مؤهل.
- **المنتج وحده في السطر:** يأخذ Odoo السعر والضريبة والحساب من المنتج.
- **الفاتورة مسودة:** تُنشأ بحالة `draft`، ويراجعها المحاسب ويرحّلها. فالترحيل قرار محاسبي، لا يتخذه الـ Module نيابة عن المستخدم.

---

## حالة الدفع

يعرض الـ Field المسمى `payment_state` في الموعد حالة الدفع من الفاتورة مباشرة، كـ Related Field غير مخزن. فلا تُنسخ حالة الدفع إلى الموعد، ولا تحتاج إلى تحديث عند تسجيل الدفع في Accounting. وهذا تطبيق لمبدأ الـ Single Source of Truth: الفاتورة مصدر حالة الدفع، والموعد يعرضها.

---

## الـ Permissions

يحتاج موظف الاستقبال إلى Permission إنشاء الفواتير. ويمنحها الـ Group المسمى `account.group_account_invoice` في Odoo 20، وهو ما يظهر في الواجهة باسم Invoicing. فيُضاف إلى الـ Groups التي يتضمنها Group الاستقبال، من الـ Integration Module نفسه:

**`custom-addons/hospital_account/security/hospital_account_security.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital.group_hospital_receptionist" model="res.groups">
        <field name="implied_ids" eval="[Command.link(ref('account.group_account_invoice'))]"/>
    </record>
</odoo>
```

يعدّل هذا الـ Record Group معرّفًا في `hospital`، بالإشارة إليه بالـ External ID الكامل. ويضيف `Command.link` الـ Group الجديد دون حذف ما يتضمنه الـ Group أصلًا. وبهذا لا يحمل `hospital` أي Permission محاسبية إذا ثُبّت وحده، وتُضاف الـ Permission عند تثبيت التكامل فقط.

---

## الواجهة

**`custom-addons/hospital_account/views/hospital_appointment_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital_appointment_view_form_inherit_account" model="ir.ui.view">
        <field name="name">hospital.appointment.form.inherit.account</field>
        <field name="model">hospital.appointment</field>
        <field name="inherit_id" ref="hospital.hospital_appointment_view_form"/>
        <field name="arch" type="xml">
            <xpath expr="//header/button[@name='action_cancel']" position="before">
                <button name="action_create_invoice" string="Create Invoice" type="object"
                        class="btn-primary" invisible="state != 'done' or invoice_id"
                        groups="hospital.group_hospital_receptionist"/>
            </xpath>
            <xpath expr="//sheet/div[hasclass('oe_title')]" position="before">
                <div class="oe_button_box" name="button_box">
                    <button name="action_view_invoice" type="object" class="oe_stat_button"
                            icon="payments" invisible="not invoice_id">
                        <div class="o_stat_info">
                            <field name="payment_state" class="o_stat_value"/>
                            <span class="o_stat_text">Invoice</span>
                        </div>
                    </button>
                </div>
            </xpath>
        </field>
    </record>
</odoo>
```

ويستدعي الـ Smart Button الـ Method المسماة `action_view_invoice`، فتُضاف إلى الـ Class `HospitalAppointment` في الملف نفسه الذي عُرّف فيه `action_create_invoice`:

**`custom-addons/hospital_account/models/hospital_appointment.py`**

```python
    def action_view_invoice(self):
        self.ensure_one()
        return self._action_view_invoices(self.invoice_id)
```

ويُضاف الـ Field المسمى `consultation_product_id` إلى Form الطبيب بالطريقة نفسها، بعد الـ Field المسمى `appointment_duration`:

**`custom-addons/hospital_account/views/hospital_doctor_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital_doctor_view_form_inherit_account" model="ir.ui.view">
        <field name="name">hospital.doctor.form.inherit.account</field>
        <field name="model">hospital.doctor</field>
        <field name="inherit_id" ref="hospital.hospital_doctor_view_form"/>
        <field name="arch" type="xml">
            <field name="appointment_duration" position="after">
                <field name="consultation_product_id"/>
            </field>
        </field>
    </record>
</odoo>
```

![Invoiced Appointment](../assets/screenshots/24-integration-with-accounting-1.png)

*الشكل 24.2: موعد منتهٍ وعليه Smart Button بحالة الدفع.*

![Appointment Invoice](../assets/screenshots/24-integration-with-accounting-2.png)

*الشكل 24.3: الفاتورة الناتجة عن الموعد.*

> [!TIP]
> يُنشئ الـ XPath الثاني منطقة `button_box` كاملة قبل `oe_title`، لأن Form الموعد في `hospital` لا يحتوي هذه المنطقة. فإذا أُضيفت لاحقًا في `hospital`، يُعدَّل الـ Expression ليضيف الزر داخلها (`//div[@name='button_box']` مع `position="inside"`) بدل إنشاء منطقة ثانية.

---

## Summary

- يُفصل التكامل مع Module قياسي في Integration Module يعتمد على الـ Modules التي يربطها، فيبقى كل منها مستقلًا، ويُعلَّم بـ `auto_install`.
- الفاتورة Record في `account.move` بـ `move_type="out_invoice"`، وأسطرها في `invoice_line_ids`، وتُولد أسطر الضرائب تلقائيًا.
- تبقى الأسعار والضرائب والحسابات في Accounting، ولا يحسب الـ Custom Module أي مبلغ.
- تُبنى قيم الفاتورة في Method منفصلة قابلة للتوسيع، وتُنشأ الفواتير مسودات يرحّلها المحاسب.
- تُعرض حالة الدفع بـ Related Field من الفاتورة دون نسخها.
- تُمنح الـ Permissions المحاسبية من الـ Integration Module بتعديل الـ Group الأصلي بـ `Command.link`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Integration Module | ‏Module يربط بين Modules مستقلة ويعتمد عليهما |
| `account.move` | الـ Model الذي يخزن الفواتير والقيود المحاسبية |
| `move_type` | نوع الـ Record في `account.move` |
| Invoice Line | سطر منتج أو خدمة في الفاتورة |
| Service Product | منتج من نوع خدمة يُستخدم في الفوترة |
| Post | ترحيل الفاتورة واعتمادها محاسبيًا |
| Payment State | حالة دفع الفاتورة |
| Prepare Method | ‏Method تبني قيم Record قبل إنشائه، وتُصمم لتكون قابلة للتوسيع |

---

## Review Questions

**1.** لماذا لا يُضاف `account` إلى `depends` في `hospital` مباشرة؟

> [!success]- الإجابة
> لأنه يجعل Accounting شرطًا لتثبيت نظام المستشفى في كل الحالات، حتى في مؤسسة تستخدم نظامًا محاسبيًا آخر. فصل التكامل في `hospital_account` يتيح تثبيت `hospital` وحده، ويُثبَّت التكامل تلقائيًا عند وجود الاثنين.

**2.** ما المشكلة في حساب سعر الكشف وضريبته في الكود، وتمريرهما في `price_unit` و`tax_ids`؟

> [!success]- الإجابة
> يكرر منطقًا موجودًا في Accounting، فإذا عدّل المحاسب السعر أو نسبة الضريبة في المنتج، لا تتأثر الفواتير الصادرة من المواعيد. ويُخرج قرار التسعير من يد المحاسبة إلى الكود. تحديد المنتج وحده يجعل Odoo يأخذ القيم من مصدرها.

**3.** لماذا تُنشأ الفاتورة مسودة وليست مرحّلة؟

> [!success]- الإجابة
> لأن الترحيل قرار محاسبي يثبت القيد في الدفاتر ويصعب التراجع عنه، ويراجعه المحاسب قبل اتخاذه. الـ Module ينشئ المستند، والمحاسبة تقرر اعتماده.

**4.** يريد Module لاحق للمختبرات إضافة سطر لكل تحليل أُجري في الموعد إلى الفاتورة. كيف يفعل ذلك دون تعديل `hospital_account`؟

> [!success]- الإجابة
> يوسّع `hospital.appointment` ويعيد تعريف `_prepare_invoice_values`، فيستدعي `super()` ويضيف أسطر التحاليل إلى `invoice_line_ids` في القيم المرجعة. وهذا سبب فصل بناء القيم في Method مستقلة.

**5.** سُجل دفع الفاتورة من Accounting. ما الذي يحتاج إلى تحديث في الموعد ليعرض أنها مدفوعة؟

> [!success]- الإجابة
> لا شيء. `payment_state` في الموعد Related Field غير مخزن، يقرأ القيمة من الفاتورة مباشرة عند كل عرض.

**6.** ماذا يحدث لـ Permissions موظف الاستقبال المحاسبية إذا أُزيل `hospital_account`؟

> [!success]- الإجابة
> تبقى كما هي. فالـ Module لم يُنشئ Record جديدًا، بل عدّل Field في Record يملكه `hospital`، وإزالة الـ Module تحذف الـ Records التي يملكها وحدها، ولا تُرجع القيم التي عدّلها في Records غيره. فيبقى `account.group_account_invoice` ضمن `implied_ids` لـ Group الاستقبال ما دام `account` مثبتًا. وإذا أريد التراجع عنه، تُكتب Function تُنفَّذ عند الإزالة بالـ Key `uninstall_hook` في الـ Manifest، أو يُزال الرابط يدويًا. وقد جُرِّب هذا السلوك على Odoo 20.

---

## Sources

- [Odoo 20 — Accounting Documentation](https://www.odoo.com/documentation/20.0/applications/finance/accounting.html)
- [Odoo 20 — `addons/account/models/account_move.py`](https://github.com/odoo/odoo/blob/20.0/addons/account/models/account_move.py)
- [Odoo 20 — `addons/account/security`](https://github.com/odoo/odoo/tree/20.0/addons/account/security)
- [Odoo 20 — Server Framework 101: Interact With Other Modules](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/13_other_module.html)

---

**Previous:** [23 Mail Chatter and Activities](23%20Mail%20Chatter%20and%20Activities.md) · [Syllabus](../SYLLABUS.md) · **Next:** [25 Record Rules and Multi-Company](25%20Record%20Rules%20and%20Multi-Company.md)
