---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 6
kind: chapter
status: complete
---
# 22 Inheritance

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#لماذا الـ Inheritance|لماذا الـ Inheritance]]
- [[#Model Inheritance|Model Inheritance]]
- [[#Extension|Extension]]
- [[#Prototype Inheritance|Prototype Inheritance]]
- [[#Delegation Inheritance|Delegation Inheritance]]
- [[#Overriding Methods|Overriding Methods]]
- [[#View Inheritance|View Inheritance]]
- [[#XPath|XPath]]
- [[#Settings Page|Settings Page]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

ذكر الفصل 01 أن تعديل سلوك النظام بكتابة كود هو الـ Customization، وذكر الفصل 02 أن الكود لا يُعدَّل في الـ Modules القياسية مباشرة. يعرض هذا الفصل الطريقة التي يتحقق بها ذلك: **Inheritance**، وهي الآلية التي تسمح لأي Module بإضافة Fields إلى Model يملكه Module آخر، وتعديل Methods فيه، وتغيير Views الخاصة به، دون لمس ملفاته.

وهذه الآلية ليست أداة للمطورين الخارجيين فقط، بل هي الطريقة التي تُبنى بها Odoo نفسها. فالـ Model المسمى `res.partner` الذي عرّفه `base` يحتوي في Database عادية عشرات الـ Fields التي أضافتها إليه `account` و`sale` و`mail` وغيرها، كما لاحظ الطالب في الفصل 06. وقد وصف الفصل 03 الـ Registry الذي يجمع هذه الامتدادات في Model واحد.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يميز بين أنواع الـ Model Inheritance الثلاثة ويختار المناسب منها لكل حالة.
2. يضيف Fields وMethods إلى Model قياسي من Module مستقل.
3. يعدّل Method قائمة باستدعاء `super()` دون إلغاء سلوكها الأصلي.
4. يكتب View Inheritance بـ XPath Expressions لإضافة Elements أو تعديلها أو إخفائها.
5. يحدد الـ Dependencies اللازمة لـ Module يوسّع Modules أخرى.

---

## لماذا الـ Inheritance

لو عُدّل ملف في Module قياسي مباشرة، لظهرت ثلاث مشكلات:

- **يضيع التعديل عند تحديث Odoo.** فـ `git pull` على الـ Source Code يستبدل الملف المعدَّل.
- **يتعذر تتبعه.** فلا يوجد مكان واحد يجمع تخصيصات المشروع، ولا يُعرف أي ملفات قياسية عُدّلت.
- **يتعارض مع Modules أخرى.** فإذا عدّل Module وآخر الـ Method نفسها، يلغي أحدهما الآخر.

والـ Inheritance يحل المشكلات الثلاث: التعديل يعيش في Custom Module، ويُطبَّق فوق الـ Module القياسي عند تحميله، وتتراكم تعديلات كل الـ Modules بترتيب الـ Dependencies.

---

## Model Inheritance

يوفر Odoo ثلاثة أنواع من الـ Model Inheritance، تتحدد بالخاصيتين `_name` و`_inherit`:

| النوع | الـ Attributes | النتيجة |
|---|---|---|
| Extension | ‏`_inherit` دون `_name` | تعديل الـ Model القائم نفسه |
| Prototype | ‏`_name` جديد و`_inherit` | ‏Model جديد يرث تعريف Model آخر |
| Delegation | `_inherits` | ‏Model جديد يرتبط بـ Record في Model آخر ويعرض Fields الخاصة به |

```mermaid
graph TB
    subgraph E["Extension"]
        E1["res.partner (base)"] --> E2["res.partner + hospital fields"]
    end
    subgraph P["Prototype"]
        P1["mail.thread (abstract)"] -.copied into.-> P2["hospital.patient"]
    end
    subgraph D["Delegation"]
        D1["hospital.doctor"] -- "user_id (_inherits)" --> D2["res.users"]
    end
```

*الشكل 22.1: الأنواع الثلاثة للـ Model Inheritance.*

---

## Extension

الـ **Extension** هو النوع الأكثر استخدامًا: Class في Custom Module يحمل `_inherit` باسم Model قائم، دون `_name`. وكل ما يُعرّف فيه يُضاف إلى الـ Model الأصلي نفسه، وإلى الـ Table الخاص به نفسه:

```python
from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    patient_ids = fields.One2many("hospital.patient", "partner_id", string="Patients")
```

بعد تحديث الـ Module، يحتوي `res.partner` الـ Field الجديد في كل مكان يُستخدم فيه: في الكود، وفي الـ Views، وفي الـ API، وفي كل الـ Modules الأخرى التي تعتمد عليه.

ويُكتب اسم الـ Class عرفًا بحسب الـ Model الموسَّع، `ResPartner`، ويوضع في ملف يحمل اسم الـ Model، `res_partner.py`، داخل `models/` في الـ Custom Module. ويُذكر الـ Module الذي عرّف الـ Model في `depends`، وهو هنا `base`.

---

## Prototype Inheritance

يُنشئ الـ **Prototype Inheritance** Model جديدًا بـ Table مستقل، ينسخ تعريف Model آخر من Fields وMethods، ويضيف إليه:

```python
class HospitalPatient(models.Model):
    _name = "hospital.patient"
    _inherit = ["mail.thread", "mail.activity.mixin"]
```

يُستخدم هذا النوع غالبًا مع **Mixins**: Models مجردة (`AbstractModel`) بلا Table، تعرّف سلوكًا مشتركًا ترثه Models كثيرة. فالـ Mixin المسمى `mail.thread` يضيف إلى أي Model يرثه سجل الرسائل والتعديلات، وهو موضوع الفصل التالي. ويقبل `_inherit` قائمة، فيرث الـ Model من عدة Mixins.

---

## Delegation Inheritance

يُنشئ الـ **Delegation Inheritance** Model جديدًا يرتبط كل Record فيه بـ Record في Model آخر عبر Many2one، ويعرض Fields ذلك الـ Record كأنها Fields خاصة به:

```python
class HospitalDoctor(models.Model):
    _name = "hospital.doctor"
    _inherits = {"res.users": "user_id"}

    user_id = fields.Many2one("res.users", required=True, ondelete="cascade")
```

عند إنشاء طبيب، يُنشأ له Record `res.users` تلقائيًا، وتظهر Fields المستخدم، كالاسم والبريد وكلمة المرور، في الطبيب مباشرة، لكن قيمها تُخزَّن في Table المستخدمين. وتستخدم Odoo هذا النوع في `res.users` نفسه، الذي يرث `res.partner` بالتفويض، فلكل مستخدم Contact يحمل اسمه وبريده.

يربط هذا النوع السجلين ربطًا وثيقًا: لا يوجد الطبيب دون مستخدم، وحذف المستخدم يحذف الطبيب بسبب `ondelete="cascade"`. ولذلك لا يستخدمه نظام المستشفى في الطبيب، لأن بعض الأطباء الزائرين لا يملكون حسابات في النظام، كما قرر الفصل 12. ويُعرض هنا لفهم سلوك Models قياسية مبنية به.

---

## Overriding Methods

يستطيع الـ Extension تعديل Method قائمة بإعادة تعريفها، واستدعاء النسخة الأصلية عبر `super()`، كما فعل الفصل 18 مع `create`:

```python
class ResPartner(models.Model):
    _inherit = "res.partner"

    def write(self, vals):
        result = super().write(vals)
        if "phone" in vals:
            # Additional behavior after the standard write
            ...
        return result
```

‏`super()` هنا لا تستدعي بالضرورة الـ Method الأصلية في `base`، بل الـ Method في الـ Module السابق في سلسلة الـ Inheritance. فإذا وسّع `account` و`hospital` الـ Method المسماة `write` في `res.partner`، وكان `hospital` يعتمد على `account`، فإن `super()` في `hospital` تستدعي نسخة `account`، وهذه تستدعي نسخة `base`. وبذلك تعمل كل التعديلات معًا.

ويترتب على ذلك أن إغفال استدعاء `super()` لا يلغي السلوك الأصلي فقط، بل يلغي تعديلات كل الـ Modules التي تسبق الـ Module في السلسلة. ولهذا تعد Methods التي تستبدل الأصل كليًا دون `super()` من أخطر الأنماط في كود Odoo.

---

## View Inheritance

تُعدَّل الـ Views القائمة بـ View جديد يحدد الـ View الأصلي في `inherit_id`، ويصف التعديلات بدل تكرار الـ View كاملًا:

```xml
<record id="res_partner_view_form_inherit_hospital" model="ir.ui.view">
    <field name="name">res.partner.form.inherit.hospital</field>
    <field name="model">res.partner</field>
    <field name="inherit_id" ref="base.view_partner_form"/>
    <field name="arch" type="xml">
        <xpath expr="//page[@name='internal_notes']" position="before">
            <page string="Patients" name="hospital_patients">
                <field name="patient_ids"/>
            </page>
        </xpath>
    </field>
</record>
```

عند طلب الـ View، يطبق Odoo كل الـ Views الموروثة على الأصل بترتيبها، ويُرسل إلى الـ Web Client الناتج النهائي. ويمكن رؤية هذا الناتج في الـ Developer Mode من قائمة المطور (أيقونة الحشرة)، بالخيار **Computed Arch**، الذي يعرض الـ Architecture بعد تطبيق كل الـ Views الموروثة.

ويُسمى الـ External ID عرفًا باسم الـ View الأصلي متبوعًا بـ `_inherit_` واسم الـ Module.

---

## XPath

يحدد الـ Element `<xpath>` موضع التعديل بـ Expression **XPath**، وهي لغة لتحديد الـ Elements في مستندات XML:

| الـ Expression | يحدد |
|---|---|
| `//field[@name='phone']` | الـ Field المسمى `phone` في أي مستوى |
| `//page[@name='internal_notes']` | الصفحة بالاسم `internal_notes` |
| `//div[@name='button_box']` | منطقة الـ Smart Buttons |
| `//group[@name='identity']` | الـ Group بالاسم `identity`، كالذي بناه الفصل 11 في Form المريض |
| `//sheet` | الـ Sheet |

| `position` | الأثر |
|---|---|
| `inside` | إضافة المحتوى داخل الـ Element في نهايته |
| `after` | إضافة المحتوى بعد الـ Element |
| `before` | إضافة المحتوى قبل الـ Element |
| `replace` | استبدال الـ Element بالمحتوى |
| `attributes` | تعديل Attributes الـ Element |
| `move` | نقل Element إلى الموضع |

### الصيغة المختصرة

عندما يكون الهدف Field، يُكتب التعديل مباشرة بالـ Element نفسه دون `<xpath>`:

```xml
<field name="phone" position="after">
    <field name="patient_ids" widget="many2many_tags"/>
</field>
```

### تعديل الـ Attributes

```xml
<xpath expr="//field[@name='vat']" position="attributes">
    <attribute name="invisible">is_company</attribute>
</xpath>
```

### قواعد كتابة الـ Expressions

- **الاعتماد على `name` لا على الموضع.** الـ Expression `//page[@name='internal_notes']` يبقى صالحًا إذا أضاف Module آخر صفحة قبله، أما `//notebook/page[3]` فيشير إلى صفحة أخرى.
- **ألا يكون الـ Expression غامضًا.** إذا طابق الـ Expression أكثر من Element، يطبق Odoo التعديل على الأول، وقد لا يكون المقصود.
- **تجنب `replace` على Elements الآخرين.** استبدال Element يلغي أي تعديل أجرته Modules أخرى عليه. والأسلم إخفاء الـ Element بـ `attributes` وإضافة البديل.

> [!WARNING]
> إذا لم يطابق الـ Expression أي Element في الـ View الأصلي، يفشل تحميل الـ Module برسالة تذكر أن الـ Element لا يمكن تحديده في الـ View الأصلي. ويحدث ذلك غالبًا عند الـ Upgrade إلى إصدار أحدث غيّر بنية الـ View، فتحتاج الـ Expressions إلى مراجعة مع كل Upgrade.

### Primary Views

بالـ Attribute `mode="primary"` على View موروث، لا يُطبَّق التعديل على الـ View الأصلي، بل يُنشأ View جديد مستقل يبدأ من نسخة الأصل. ويُستخدم لبناء نسخة معدلة من View تُستخدم في Action محدد، دون التأثير في الـ View الأصلي في بقية الشاشات.

---

## Settings Page

تقريبًا كل Module حقيقي يحتاج إعدادات يضبطها المسؤول دون تعديل الكود، كتفعيل ميزة أو تحديد قيمة افتراضية. ويعرضها Odoo كلها في صفحة واحدة: **Settings**. وهذه الصفحة تطبيق مباشر للـ Inheritance: يوسّع كل Module الـ Model نفسه، `res.config.settings`، ويضيف قسمه إلى الـ View نفسها.

### الـ Model

‏`res.config.settings` هو `TransientModel`، فلا تُحفظ فيه القيم نفسها. بل يحدد كل Field فيه أين تُحفظ قيمته، وأكثر الطرق شيوعًا الـ Attribute `config_parameter`:

**`custom-addons/hospital/models/res_config_settings.py`**

```python
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    hospital_send_reminders = fields.Boolean(
        string="Appointment Reminders",
        config_parameter="hospital.send_reminders",
    )
```

ويُضاف السطر `from . import res_config_settings` إلى `models/__init__.py`.

يقرأ Odoo قيمة الـ Field عند فتح صفحة الإعدادات من **System Parameter** بالـ Key المحدد، ويكتبها فيه عند الضغط على Save. والـ System Parameters هي Records في الـ Model المسمى `ir.config_parameter`، كل منها Key وقيمة نصية، وتظهر في **Settings ‣ Technical ‣ System Parameters**. ويبدأ الـ Key عرفًا باسم الـ Module، كـ `hospital.send_reminders`.

### القراءة في الكود

يقرأ الكود الإعداد من `ir.config_parameter` مباشرة، بـ Methods تحدد نوع القيمة:

```python
send = self.env["ir.config_parameter"].sudo().get_bool("hospital.send_reminders")
```

| الـ Method | القيمة المرجعة |
|---|---|
| `get_bool(key, default=False)` | `bool` |
| `get_int(key, default=0)` | `int` |
| `get_float(key, default=0.0)` | `float` |
| `get_str(key, default="")` | `str` |
| ‏`set_bool` و`set_int` و`set_float` و`set_str` | تعيين القيمة |

ويُستخدم `sudo()` لأن Permission الوصول إلى `ir.config_parameter` تقتصر على الـ Group المسمى `base.group_system`، بينما يُقرأ الإعداد من كود قد يعمل بـ Permissions أي مستخدم. ولا خطر في ذلك، لأن الكود لا يُرجع إلا قيمة هذا الـ Key وحده.

> [!NOTE]
> كانت هذه القيم تُقرأ في الإصدارات السابقة بـ `get_param(key)`، الذي يُرجع نصًا دائمًا، فيحتاج الكود إلى تحويله. وحلت محله في Odoo 20 الـ Methods المحددة للنوع، ولم تعد الـ Method القديمة موجودة، فالكود المنقول من إصدار سابق يحتاج تعديلًا.

### الـ View

تُضاف إلى صفحة الإعدادات صفحة الـ Module بـ View Inheritance للـ View المسماة `base.res_config_settings_view_form`، بالـ Elements الخاصة بها:

**`custom-addons/hospital/views/res_config_settings_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_config_settings_view_form" model="ir.ui.view">
        <field name="name">res.config.settings.view.form.inherit.hospital</field>
        <field name="model">res.config.settings</field>
        <field name="inherit_id" ref="base.res_config_settings_view_form"/>
        <field name="arch" type="xml">
            <xpath expr="//form" position="inside">
                <app data-string="Hospital" string="Hospital" name="hospital">
                    <block title="Appointments" name="hospital_appointments">
                        <setting help="Email patients the day before their confirmed appointments">
                            <field name="hospital_send_reminders"/>
                        </setting>
                    </block>
                </app>
            </xpath>
        </field>
    </record>
</odoo>
```

| الـ Element | الوظيفة |
|---|---|
| `<app>` | قسم الـ Module في الشريط الجانبي لصفحة الإعدادات |
| `<block>` | مجموعة إعدادات بعنوان |
| `<setting>` | إعداد واحد، ويعرض الـ Field ونص المساعدة |

ويفتح الصفحة Action على `res.config.settings` بالـ Context `{'module': 'hospital'}`، فتُفتح على قسم المستشفى مباشرة. ويُقيَّد الـ Menu الخاص به بالـ Group المسمى `base.group_system`، لأن حفظ الإعدادات يتطلب Permissions مدير النظام. يوضع الـ Action في الملف نفسه بعد الـ View، والـ Menu في ملف الـ Menus تحت Menu Configuration:

**‏`custom-addons/hospital/views/res_config_settings_views.xml`** (الإضافة، داخل `<odoo>`)

```xml
<record id="hospital_settings_action" model="ir.actions.act_window">
    <field name="name">Settings</field>
    <field name="res_model">res.config.settings</field>
    <field name="view_mode">form</field>
    <field name="context">{'module': 'hospital'}</field>
</record>
```

**‏`custom-addons/hospital/views/hospital_menus.xml`** (الإضافة)

```xml
<menuitem id="hospital_menu_settings"
          name="Settings"
          parent="hospital_menu_configuration"
          action="hospital_settings_action"
          sequence="1"
          groups="base.group_system"/>
```

ويُضاف `views/res_config_settings_views.xml` إلى `data` في الـ Manifest قبل ملف الـ Menus.

![Hospital Settings](../assets/screenshots/22-inheritance-1.png)

*الشكل 22.2: إعداد Appointment Reminders في صفحة Settings.*

### القيمة الافتراضية

إذا لم يوجد System Parameter بالـ Key، تُرجع `get_bool` قيمتها الافتراضية، وهي `False`. فإذا أريد أن يكون الإعداد مفعّلًا عند التثبيت، يُنشأ الـ Parameter في ملف بيانات بـ `noupdate="1"`، حتى لا يستعيد التحديث قيمته بعد أن يغيّرها المسؤول:

**`custom-addons/hospital/data/hospital_config_data.xml`**

```xml
<odoo noupdate="1">
    <record id="config_send_reminders" model="ir.config_parameter">
        <field name="key">hospital.send_reminders</field>
        <field name="value">True</field>
    </record>
</odoo>
```

ويُضاف الملف إلى `data` في الـ Manifest.

---

## تطبيق على المستشفى

يربط هذا القسم الـ Contacts بالمرضى: يعرض في Form الـ Contact زرًا بعدد ملفات المرضى المرتبطة به، فيرى موظف الاستقبال عند فتح Contact ما إذا كان مريضًا مسجلًا.

**`custom-addons/hospital/models/res_partner.py`**

```python
from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    patient_ids = fields.One2many("hospital.patient", "partner_id", string="Patients")
    patient_count = fields.Integer(compute="_compute_patient_count")

    @api.depends("patient_ids")
    def _compute_patient_count(self):
        counts = dict(self.env["hospital.patient"]._read_group(
            [("partner_id", "in", self.ids)], ["partner_id"], ["__count"],
        ))
        for partner in self:
            partner.patient_count = counts.get(partner, 0)

    def action_view_patients(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Patients"),
            "res_model": "hospital.patient",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {"default_partner_id": self.id, "default_name": self.name},
        }
```

**‏`custom-addons/hospital/models/__init__.py`** (الإضافة)

```python
from . import res_partner
```

**`custom-addons/hospital/views/res_partner_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_partner_view_form_inherit_hospital" model="ir.ui.view">
        <field name="name">res.partner.form.inherit.hospital</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <xpath expr="//div[@name='button_box']" position="inside">
                <button name="action_view_patients" type="object"
                        class="oe_stat_button" icon="group"
                        invisible="not patient_count"
                        groups="hospital.group_hospital_receptionist,hospital.group_hospital_doctor">
                    <field name="patient_count" widget="statinfo" string="Patient Files"/>
                </button>
            </xpath>
        </field>
    </record>
</odoo>
```

قرارات التصميم:

- **‏`groups` على الزر:** موظفو الأقسام الأخرى الذين يفتحون الـ Contacts لا يحتاجون إلى رؤية الزر، ولا يملكون Permission فتح المرضى أصلًا.
- **‏`invisible="not patient_count"`:** لا يظهر الزر للـ Contacts التي ليست مرضى.
- **‏`patient_count` غير مخزن:** يُحسب عند فتح الـ Form، ولا حاجة لتخزينه في Table `res.partner` الذي تقرؤه كل الـ Modules.

ويُضاف ملف الـ View إلى الـ Manifest. ولا تتغير `depends`، لأن `res.partner` و`base.view_partner_form` معرفان في `base`.

![Patient Files Smart Button](../assets/screenshots/22-inheritance-2.png)

*الشكل 22.3: الـ Smart Button المسمى Patient Files في شاشة الـ Contact.*

---

## Summary

- الـ Inheritance يعدل سلوك الـ Modules القائمة من Custom Module، دون تعديل ملفاتها، وبما يتوافق مع Modules أخرى.
- الـ Extension بـ `_inherit` دون `_name` يعدل الـ Model القائم نفسه والـ Table الخاص به.
- الـ Prototype بـ `_name` و`_inherit` ينشئ Model جديدًا يرث التعريف، ويُستخدم مع الـ Mixins.
- الـ Delegation بـ `_inherits` يربط كل Record بـ Record في Model آخر ويعرض Fields الخاصة به.
- ‏`super()` يستدعي الـ Method في الـ Module السابق في السلسلة، وإغفاله يلغي تعديلات كل ما قبله.
- الـ View Inheritance يحدد الأصل في `inherit_id`، ويصف التعديلات بـ XPath وبـ `position`.
- تُكتب XPath Expressions بالـ Attribute `name`، ويُفضَّل الإخفاء على `replace`، وتُراجع الـ Expressions مع كل Upgrade.
- صفحة الإعدادات توسيع لـ `res.config.settings` وللـ View الخاصة به، وتُحفظ القيم في System Parameters تُقرأ بـ `get_bool` وأخواتها.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Inheritance | تعديل Model أو View قائم من Module آخر |
| Extension | إضافة Fields وMethods إلى Model قائم بـ `_inherit` |
| Prototype Inheritance | إنشاء Model جديد يرث تعريف Model آخر |
| Delegation Inheritance | ربط كل Record بـ Record في Model آخر وعرض Fields الخاصة به (`_inherits`) |
| Mixin | ‏`AbstractModel` يعرف سلوكًا مشتركًا ترثه Models أخرى |
| Override | إعادة تعريف Method قائمة مع استدعاء الأصلية |
| View Inheritance | تعديل View قائم بـ View يحدد الأصل في `inherit_id` |
| XPath | لغة لتحديد الـ Elements في مستندات XML |
| `position` | نوع التعديل في الموضع المحدد |
| Primary View | ‏View مبني على آخر بالـ Inheritance دون تعديل الأصل |
| `res.config.settings` | الـ Model الذي توسّعه الـ Modules لإضافة إعداداتها إلى صفحة Settings |
| System Parameter | Record فيه Key وقيمة في `ir.config_parameter` يحفظ إعدادًا عامًا |

---

## Review Questions

**1.** حدد نوع الـ Inheritance لكل حالة: (أ) إضافة Field "رقم الملف الطبي" إلى الـ Contacts، (ب) إضافة سجل الرسائل إلى المواعيد، (ج) Model للموظفين يكون لكل موظف فيه حساب مستخدم يحمل اسمه وبريده.

> [!success]- الإجابة
> - أ) Extension بـ `_inherit = "res.partner"`.
> - ب) Prototype بـ Inheritance الـ Mixin المسمى `mail.thread` في الـ Model الخاص بالمواعيد.
> - ج) Delegation بـ `_inherits = {"res.users": "user_id"}`.

**2.** وسّع مطور `write` في `res.partner` بهذا الشكل. ما الأثر على Modules أخرى؟

```python
def write(self, vals):
    if "phone" in vals:
        vals["phone"] = vals["phone"].replace(" ", "")
    return models.Model.write(self, vals)
```

> [!success]- الإجابة
> يستدعي `models.Model.write` مباشرة بدل `super().write`، فيتخطى كل امتدادات `write` في الـ Modules التي تسبقه في السلسلة، مثل `mail` و`account`. فلا يُسجَّل التعديل في سجل الرسائل، ولا تُطبَّق منطقيات تلك الـ Modules. الصحيح `return super().write(vals)`.

**3.** لماذا يُكتب `//page[@name='internal_notes']` بدل `//notebook/page[4]`؟

> [!success]- الإجابة
> لأن الموضع الرقمي يتغير إذا أضاف Module آخر صفحة قبلها، أو غيّر إصدار أحدث ترتيب الصفحات، فيُطبَّق التعديل على صفحة خاطئة. أما الاسم فيبقى ثابتًا.

**4.** يريد مطور إخفاء الـ Field المسمى `website` في Form الـ Contact. لماذا يُفضَّل `position="attributes"` على `position="replace"`؟

> [!success]- الإجابة
> لأن `replace` يحذف الـ Element من الـ View الناتج، فيلغي أي تعديل أجرته Modules أخرى عليه أو أضافته بالإشارة إليه، وقد يفشل تحميلها. أما إضافة `invisible` بـ `attributes` فتخفيه مع إبقائه موجودًا في الـ Architecture.

**5.** بعد Upgrade Odoo إلى إصدار أحدث، فشل تحميل Custom Module برسالة تفيد بأن Element لا يمكن تحديده في الـ View الأصلي. ما السبب وما الحل؟

> [!success]- الإجابة
> غيّر الإصدار الجديد بنية الـ View الأصلي، فلم يعد XPath Expression يطابق أي Element. الحل مراجعة الـ View الأصلي في الإصدار الجديد، وتحديث الـ Expression ليشير إلى الـ Element المطلوب أو ما يقابله.

**6.** لماذا لا يُحتاج إلى إضافة Module جديد إلى `depends` عند توسيع `res.partner` و`base.view_partner_form`؟

> [!success]- الإجابة
> لأن الاثنين معرفان في `base`، وهو موجود في `depends` الخاص بـ `hospital`. أما إذا وُسِّع Model أو View من Module آخر، كـ `account`، فيجب إضافته إلى `depends`.

**7.** أضاف مطور إلى `res.config.settings` الـ Field المسمى `hospital_send_reminders` بـ `config_parameter`، وكتب في الـ Cron `if self.env["ir.config_parameter"].get_param("hospital.send_reminders"):`. ما المشكلتان؟

> [!success]- الإجابة
> - ‏`get_param` غير موجودة في Odoo 20، وتُستخدم بدلها `get_bool`، التي تُرجع قيمة منطقية لا نصًا.
> - القراءة دون `sudo()` تفشل للمستخدمين الذين ليسوا مديري نظام، والـ Cron نفسه يعمل بالـ Superuser لكن الكود قد يُستدعى من مواضع أخرى. الصحيح: `self.env["ir.config_parameter"].sudo().get_bool("hospital.send_reminders")`.

---

## Sources

- [Odoo 20 — ORM API: Inheritance and Extension](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — View Records: Inheritance](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_records.html)
- [Odoo 20 — Server Framework 101: Inheritance](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/12_inheritance.html)
- [Odoo 20 — Server Framework 101: Interact With Other Modules](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/13_other_module.html)
- [Odoo 20 — `odoo/addons/base/views/res_partner_views.xml`](https://github.com/odoo/odoo/blob/20.0/odoo/addons/base/views/res_partner_views.xml)

---

**Previous:** [Project 5 - Scheduling and Reports](../05%20-%20User%20Interface/Project%205%20-%20Scheduling%20and%20Reports.md) · [Syllabus](../SYLLABUS.md) · **Next:** [23 Mail Chatter and Activities](23%20Mail%20Chatter%20and%20Activities.md)
