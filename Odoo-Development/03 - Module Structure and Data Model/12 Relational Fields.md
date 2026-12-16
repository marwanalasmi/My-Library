---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 12 Relational Fields

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- ‏[[#‏Relational Fields في Odoo|Relational Fields في Odoo]]
- [[#Many2one|Many2one]]
- [[#One2many|One2many]]
- [[#Many2many|Many2many]]
- [[#Commands|Commands]]
- ‏[[#‏Relational Fields في الـ Views|Relational Fields في الـ Views]]
- [[#Data Model المستشفى|Data Model المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

لا تعيش البيانات في نظام ERP معزولة. فالموعد لا معنى له دون مريض وطبيب، والفاتورة لا معنى لها دون عميل. وتُمثَّل هذه الروابط في Odoo بـ **Relational Fields**، وهي ما يحول مجموعة Tables منفصلة إلى Data Model مترابط.

يعرض هذا الفصل الأنواع الثلاثة من الـ Relational Fields، ويربط كلًا منها بما يقابله في الـ Relational Database، وهي مفاهيم يفترض المقرر معرفتها مسبقًا كما ورد في الفصل 00. ثم يبني بقية الـ Models التي صممها Project 1: الطبيب والتخصص والموعد وسطر الوصفة.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يختار نوع الـ Relational Field المناسب لكل علاقة بين Model وآخر.
2. يحدد ما يُنشئه الـ ORM في الـ Database لكل نوع: Column، أو لا شيء، أو Table وسيطًا.
3. يختار سياسة `ondelete` المناسبة لكل علاقة Many2one ويبرر اختياره.
4. يعدّل Relational Fields من الكود باستخدام الـ `Command` API.
5. يعرض الـ Relational Fields في الـ Views، بما فيها القوائم المضمنة داخل الـ Form.

---

## ‏Relational Fields في Odoo

| الـ Field | العلاقة | ما يُخزَّن في الـ Database | القيمة في Python |
|---|---|---|---|
| `Many2one` | كل Record يشير إلى Record واحد | Column Foreign Key في Table الـ Model نفسه | ‏Recordset من Record واحد أو فارغ |
| `One2many` | كل Record يرتبط بعدة Records تشير إليه | لا شيء، فهو الجانب العكسي لـ Many2one | ‏Recordset من صفر أو أكثر |
| `Many2many` | عدة Records ترتبط بعدة Records | Table وسيط (Relation Table) | ‏Recordset من صفر أو أكثر |

ويتبع اسم الـ Relational Field عرفًا ثابتًا في Odoo: ينتهي اسم الـ Many2one بـ `_id`، مثل `patient_id`، وينتهي اسم الـ One2many والـ Many2many بـ `_ids`، مثل `appointment_ids`. يجعل هذا العرف نوع الـ Field واضحًا من اسمه في أي مكان يظهر فيه.

---

## Many2one

يربط الـ **Many2one** كل Record بـ Record واحد من Model آخر، ويقابل علاقة Many-to-One في الـ Database. فكل موعد يخص مريضًا واحدًا، والمريض الواحد له مواعيد كثيرة.

```python
patient_id = fields.Many2one("hospital.patient", string="Patient", required=True)
```

الـ Parameter الأول هو الـ **Comodel**، أي الـ Model الذي يشير إليه الـ Field. ويُنشئ الـ ORM في الـ Table `hospital_appointment` Column باسم `patient_id`، بـ Foreign Key إلى `hospital_patient.id`. وهذا تطبيق مباشر للقاعدة التي وردت في Readiness Check في الفصل 00: الـ Foreign Key في جانب الـ Many.

### `ondelete`

تحدد هذه الـ Attribute ما يحدث للـ Records المرتبطة عندما يُحذف الـ Record الذي تشير إليه:

| القيمة | الأثر عند حذف المريض | متى تُستخدم |
|---|---|---|
| `"set null"` | تُفرَّغ قيمة `patient_id` في المواعيد | العلاقة اختيارية ولا يتأثر الـ Record بفقدها |
| `"restrict"` | يُمنع حذف المريض ما دامت له مواعيد | الـ Record المرتبط له قيمة تاريخية لا يجوز فقدها |
| `"cascade"` | تُحذف المواعيد معه | الـ Record المرتبط جزء من الـ Record الأب ولا معنى له دونه |

إذا لم تُحدَّد `ondelete`، يختار Odoo 20 القيمة `"restrict"` للـ Required Field، و`"set null"` لغيره. ولا يقبل `"set null"` مع `required=True`، لأن تفريغ Required Field تناقض.

ويُعدّ اختيار `ondelete` قرار تصميم يمس سلامة البيانات. فالمواعيد Records طبية ومالية، ولا يجوز أن تُحذف بحذف المريض، فتأخذ `"restrict"`. أما سطر الوصفة فجزء من الموعد لا معنى له دونه، فيأخذ `"cascade"`.

### `domain`

يمكن تقييد الـ Records التي يُسمح باختيارها في الـ Many2one بالـ Attribute `domain`. فالمثال التالي يقصر اختيار المستخدم المرتبط بالطبيب على المستخدمين الداخليين، مستبعدًا مستخدمي الـ Portal، بالاعتماد على الـ Field المسمى `share` في `res.users`، وقيمته `True` لمن لا يملك الوصول إلى الـ Backend:

```python
user_id = fields.Many2one(
    "res.users",
    string="Related User",
    domain="[('share', '=', False)]",
)
```

يطبَّق هذا الـ Domain على قائمة الاختيار في الواجهة فقط، وسيعرض الفصل 17 كيف يُضمن شرط كهذا على مستوى البيانات. ولا حاجة إلى Domain لاستبعاد الـ Records المؤرشفة، لأن الـ ORM يستبعدها افتراضيًا كما ورد في الفصل 09.

---

## One2many

الـ **One2many** هو الجانب العكسي لـ Many2one. ولا يُنشئ أي Column في الـ Database، بل يعرض الـ Records التي تشير إلى الـ Record الحالي عبر Many2one موجود:

```python
# In hospital.patient
appointment_ids = fields.One2many("hospital.appointment", "patient_id", string="Appointments")
```

الـ Parameter الثاني هو الـ **Inverse Field**: اسم الـ Many2one في الـ Comodel الذي يشير إلى هذا الـ Model. ولا يُعرَّف One2many دون Many2one مقابل له.

والـ One2many مناسب في حالتين:

- **عرض الـ Records المرتبطة:** مثل قائمة مواعيد المريض في شاشته.
- **الـ Records التابعة:** مثل أسطر الوصفة داخل الموعد، التي تُنشأ وتُعدَّل وتُحذف من شاشة الموعد نفسها، كما تُدار أسطر الفاتورة داخل الفاتورة.

---

## Many2many

يربط الـ **Many2many** عدة Records بعدة Records، كالطبيب الذي له أكثر من تخصص، والتخصص الذي يضم أكثر من طبيب:

```python
# In hospital.doctor
specialty_ids = fields.Many2many("hospital.specialty", string="Specialties")
```

يُنشئ الـ ORM Table وسيطًا بعمودين يحمل كل منهما Foreign Key إلى أحد الـ Tables الاثنين. واسمه الافتراضي مكوَّن من اسمي الـ Tables الاثنين بترتيب أبجدي، مضافًا إليهما `_rel`، واسم كل Column هو اسم الـ Table الخاص به مضافًا إليه `_id`. فالـ Table هنا هو `hospital_doctor_hospital_specialty_rel`، وعموداه `hospital_doctor_id` و`hospital_specialty_id`.

ولأن هذه الأسماء تُشتق بالطريقة نفسها من الجهتين، فإن تعريف الجانب العكسي في الـ Model الآخر دون تحديد الـ Table يقرأ العلاقة نفسها. لكن تحديد اسم الـ Table وعموديه صراحةً يصبح ضروريًا في حالتين:

- وجود أكثر من علاقة Many2many بين الـ Models نفسها، كأن يكون للطبيب تخصصات أساسية وأخرى فرعية. فالاسم المولد واحد للعلاقتين، فتختلطان في Table واحد ما لم يُعطَ كل منهما اسمه.
- تجاوز الاسم المولد الحد الأقصى لطول الأسماء في PostgreSQL، وهو ما يحدث مع أسماء الـ Models الطويلة.

ويختار المقرر تحديدها صراحةً في الجهتين حتى تكون العلاقة واضحة لمن يقرأ أيًا من الـ Models الاثنين:

```python
# In hospital.specialty — the inverse side of the same relation
doctor_ids = fields.Many2many(
    "hospital.doctor",
    "hospital_doctor_hospital_specialty_rel",  # relation table
    "hospital_specialty_id",                   # column for this model
    "hospital_doctor_id",                      # column for the comodel
    string="Doctors",
)
```

---

## Commands

تُقرأ الـ Relational Fields في Python كـ Recordsets، لكن الكتابة فيها، سواء عند `create` أو `write`، تحتاج إلى صيغة تحدد العملية المطلوبة: هل يُضاف Record جديد، أم يُربط Record موجود، أم يُفك الربط، أم يُحذف الـ Record المرتبط؟ ويوفر Odoo لذلك الـ **Command** API:

```python
from odoo.fields import Command
```

| الـ Command | الأثر | الصيغة الرقمية المكافئة |
|---|---|---|
| `Command.create(values)` | إنشاء Record جديد وربطه | `(0, 0, values)` |
| `Command.update(id, values)` | تعديل Record مرتبط | `(1, id, values)` |
| `Command.delete(id)` | حذف الـ Record المرتبط من الـ Database | `(2, id, 0)` |
| `Command.unlink(id)` | فك الربط دون حذف الـ Record | `(3, id, 0)` |
| `Command.link(id)` | ربط Record موجود | `(4, id, 0)` |
| `Command.clear()` | فك كل الروابط | `(5, 0, 0)` |
| `Command.set(ids)` | استبدال كل الروابط بالقائمة المحددة | `(6, 0, ids)` |

مثال: إنشاء موعد مع وصفته في عملية واحدة، ثم إضافة تخصص لطبيب:

```python
appointment = env["hospital.appointment"].create({
    "patient_id": patient.id,
    "doctor_id": doctor.id,
    "start": "2026-12-01 09:00:00",
    "prescription_line_ids": [
        Command.create({"medicine": "Paracetamol 500mg", "dosage": "1 tablet every 8 hours", "duration_days": 3}),
        Command.create({"medicine": "Vitamin D 1000 IU", "dosage": "1 tablet daily", "duration_days": 30}),
    ],
})

doctor.write({"specialty_ids": [Command.link(cardiology.id)]})
```

الصيغة الرقمية هي الصيغة الأصلية، وما زالت مستخدمة في ملفات XML، كما في `eval="[(4, ref('base.group_user'))]"` الذي ظهر في الفصل 10. أما في Python فيُفضَّل الـ `Command` API لوضوحه.

---

## ‏Relational Fields في الـ Views

### Many2one

يُعرض الـ Many2one Field اختيار يبحث في الـ Comodel بالاسم. ويمكن تقييد ما يتيحه للمستخدم:

```xml
<field name="patient_id" options="{'no_create': True}"/>
```

تمنع `no_create` إنشاء مريض جديد من داخل Field الاختيار، وهو قرار يناسب البيانات التي يجب أن تُسجَّل من شاشتها الكاملة.

### ‏One2many داخل الـ Form

يُعرض الـ One2many داخل الـ Form قائمة مضمنة. وإذا عُرِّفت فيه `<list>` بالـ Attribute `editable`، تُحرَّر الأسطر داخل الـ Table مباشرة:

```xml
<field name="prescription_line_ids">
    <list editable="bottom">
        <field name="medicine"/>
        <field name="dosage"/>
        <field name="duration_days"/>
    </list>
</field>
```

### Many2many

يُعرض الـ Many2many افتراضيًا قائمة، ويُستخدم معه غالبًا الـ Widget المسمى `many2many_tags` ليظهر Tags في سطر واحد:

```xml
<field name="specialty_ids" widget="many2many_tags"/>
```

---

## Data Model المستشفى

يبني هذا القسم بقية الـ Models التي صممها Project 1.

```mermaid
erDiagram
    RES_PARTNER ||--o{ HOSPITAL_PATIENT : "partner_id"
    HOSPITAL_PATIENT ||--o{ HOSPITAL_APPOINTMENT : "patient_id"
    RES_USERS ||--o| HOSPITAL_DOCTOR : "user_id"
    HOSPITAL_DOCTOR }o--o{ HOSPITAL_SPECIALTY : "specialty_ids"
    HOSPITAL_DOCTOR ||--o{ HOSPITAL_APPOINTMENT : "doctor_id"
    HOSPITAL_APPOINTMENT ||--o{ HOSPITAL_PRESCRIPTION_LINE : "appointment_id"
```

*الشكل 12.1: Data Model المستشفى بعد هذا الفصل.*

### المريض

يُضاف إلى المريض ربط بـ `res.partner` لبيانات الاتصال، وقائمة مواعيده.

**‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافات)

```python
    partner_id = fields.Many2one("res.partner", string="Contact", ondelete="restrict")
    appointment_ids = fields.One2many("hospital.appointment", "patient_id", string="Appointments")
```

يُستخدم `"restrict"` لأن جهة الاتصال ستُستخدم في الفواتير في الفصل 24، فلا يجوز أن يفقد المريض صلته بها بحذفها.

### التخصص والطبيب

**`custom-addons/hospital/models/hospital_specialty.py`**

```python
from odoo import fields, models


class HospitalSpecialty(models.Model):
    _name = "hospital.specialty"
    _description = "Medical Specialty"
    _order = "name"

    name = fields.Char(required=True, translate=True)
    doctor_ids = fields.Many2many(
        "hospital.doctor",
        "hospital_doctor_hospital_specialty_rel",
        "hospital_specialty_id",
        "hospital_doctor_id",
        string="Doctors",
    )
    active = fields.Boolean(default=True)
```

**`custom-addons/hospital/models/hospital_doctor.py`**

```python
from odoo import fields, models


class HospitalDoctor(models.Model):
    _name = "hospital.doctor"
    _description = "Doctor"
    _order = "name"

    name = fields.Char(required=True)
    user_id = fields.Many2one("res.users", string="Related User", ondelete="set null")
    specialty_ids = fields.Many2many(
        "hospital.specialty",
        "hospital_doctor_hospital_specialty_rel",
        "hospital_doctor_id",
        "hospital_specialty_id",
        string="Specialties",
    )
    appointment_ids = fields.One2many("hospital.appointment", "doctor_id", string="Appointments")
    active = fields.Boolean(default=True)
```

يربط `user_id` الطبيب بحساب الدخول الخاص به. وهذا الربط هو ما سيسمح في الفصل 25 بتقييد كل طبيب بمواعيده. وهو اختياري لأن المستشفى قد يسجل أطباء زائرين لا يستخدمون النظام.

### الموعد وسطر الوصفة

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
from odoo import fields, models


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    _description = "Appointment"
    _order = "start desc"

    name = fields.Char(string="Reference", required=True, copy=False, default="New")
    patient_id = fields.Many2one("hospital.patient", required=True, ondelete="restrict", index=True)
    doctor_id = fields.Many2one("hospital.doctor", required=True, ondelete="restrict", index=True)
    start = fields.Datetime(required=True, default=fields.Datetime.now)
    duration = fields.Float(string="Duration (hours)", default=0.5)
    state = fields.Selection([
        ("draft", "Draft"),
        ("confirmed", "Confirmed"),
        ("done", "Done"),
        ("cancelled", "Cancelled"),
    ], default="draft", required=True)
    doctor_note = fields.Text()
    prescription_line_ids = fields.One2many(
        "hospital.prescription.line", "appointment_id", string="Prescription"
    )


class HospitalPrescriptionLine(models.Model):
    _name = "hospital.prescription.line"
    _description = "Prescription Line"
    _rec_name = "medicine"

    appointment_id = fields.Many2one("hospital.appointment", required=True, ondelete="cascade", index=True)
    medicine = fields.Char(required=True)
    dosage = fields.Char()
    duration_days = fields.Integer(string="Duration (days)")
```

قرارات التصميم في هذا الملف:

- ‏`patient_id` و`doctor_id` يحملان Index لأن البحث عن مواعيد مريض أو طبيب هو أكثر الـ Queries تكرارًا.
- ‏`default=fields.Datetime.now` تمرر الـ Function دون استدعاء، كما شرح الفصل 09.
- ‏`name` مؤقتًا بقيمة `"New"`، وسيُولَّد له رقم مرجعي متسلسل في الفصل 18.
- وُضع الـ Models الاثنان في ملف واحد لأن سطر الوصفة لا يُستخدم إلا داخل الموعد، وهو عرف متبع في الـ Modules القياسية للـ Models التابعة.

**`custom-addons/hospital/models/__init__.py`**

```python
from . import hospital_patient
from . import hospital_specialty
from . import hospital_doctor
from . import hospital_appointment
```

### الـ Permissions

**‏`custom-addons/hospital/security/ir.access.csv`** (الأسطر الجديدة)

```csv
access_hospital_specialty_receptionist,hospital.specialty receptionist,hospital.specialty,hospital.group_hospital_receptionist,r,
access_hospital_specialty_doctor,hospital.specialty doctor,hospital.specialty,hospital.group_hospital_doctor,r,
access_hospital_specialty_manager,hospital.specialty manager,hospital.specialty,hospital.group_hospital_manager,crud,
access_hospital_doctor_receptionist,hospital.doctor receptionist,hospital.doctor,hospital.group_hospital_receptionist,r,
access_hospital_doctor_doctor,hospital.doctor doctor,hospital.doctor,hospital.group_hospital_doctor,r,
access_hospital_doctor_manager,hospital.doctor manager,hospital.doctor,hospital.group_hospital_manager,crud,
access_hospital_appointment_receptionist,hospital.appointment receptionist,hospital.appointment,hospital.group_hospital_receptionist,cru,
access_hospital_appointment_doctor,hospital.appointment doctor,hospital.appointment,hospital.group_hospital_doctor,ru,
access_hospital_appointment_manager,hospital.appointment manager,hospital.appointment,hospital.group_hospital_manager,crud,
access_hospital_prescription_line_receptionist,hospital.prescription.line receptionist,hospital.prescription.line,hospital.group_hospital_receptionist,r,
access_hospital_prescription_line_doctor,hospital.prescription.line doctor,hospital.prescription.line,hospital.group_hospital_doctor,crud,
access_hospital_prescription_line_manager,hospital.prescription.line manager,hospital.prescription.line,hospital.group_hospital_manager,crud,
```

يملك الطبيب كل العمليات على أسطر الوصفة لأنه من يكتبها، بينما يقرؤها موظف الاستقبال فقط. ويملك الطبيب قراءة المواعيد وتعديلها دون إنشائها أو حذفها، لأن الحجز من مهام الاستقبال.

### الـ Views

ملف الموعد يوضح عرض الـ Relational Fields الثلاثة:

**`custom-addons/hospital/views/hospital_appointment_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital_appointment_view_list" model="ir.ui.view">
        <field name="name">hospital.appointment.list</field>
        <field name="model">hospital.appointment</field>
        <field name="arch" type="xml">
            <list>
                <field name="name"/>
                <field name="start"/>
                <field name="patient_id"/>
                <field name="doctor_id"/>
                <field name="state"/>
            </list>
        </field>
    </record>

    <record id="hospital_appointment_view_form" model="ir.ui.view">
        <field name="name">hospital.appointment.form</field>
        <field name="model">hospital.appointment</field>
        <field name="arch" type="xml">
            <form>
                <sheet>
                    <div class="oe_title">
                        <h1><field name="name" readonly="1"/></h1>
                    </div>
                    <group>
                        <group>
                            <field name="patient_id" options="{'no_create': True}"/>
                            <field name="doctor_id" options="{'no_create': True}"/>
                        </group>
                        <group>
                            <field name="start"/>
                            <field name="duration" widget="float_time"/>
                            <field name="state"/>
                        </group>
                    </group>
                    <notebook>
                        <page string="Prescription" name="prescription">
                            <field name="prescription_line_ids">
                                <list editable="bottom">
                                    <field name="medicine"/>
                                    <field name="dosage"/>
                                    <field name="duration_days"/>
                                </list>
                            </field>
                        </page>
                        <page string="Doctor Notes" name="doctor_notes">
                            <field name="doctor_note"/>
                        </page>
                    </notebook>
                </sheet>
            </form>
        </field>
    </record>

    <record id="hospital_appointment_view_search" model="ir.ui.view">
        <field name="name">hospital.appointment.search</field>
        <field name="model">hospital.appointment</field>
        <field name="arch" type="xml">
            <search>
                <field name="name"/>
                <field name="patient_id"/>
                <field name="doctor_id"/>
                <filter name="group_doctor" string="Doctor" context="{'group_by': 'doctor_id'}"/>
                <filter name="group_state" string="Status" context="{'group_by': 'state'}"/>
            </search>
        </field>
    </record>

    <record id="hospital_appointment_action" model="ir.actions.act_window">
        <field name="name">Appointments</field>
        <field name="res_model">hospital.appointment</field>
        <field name="path">appointments</field>
        <field name="view_mode">list,form</field>
    </record>
</odoo>
```

يعرض الـ Widget المسمى `float_time` المدة بصيغة الساعات والدقائق، فالقيمة `0.5` تظهر `00:30`. أما Views الطبيب والتخصص، وتبويب المواعيد في Form المريض، فتُبنى بالنمط نفسه في Project 3.

### التخصصات الأساسية

تُحمَّل مع الـ Module تخصصات أساسية يستطيع المدير تعديلها أو أرشفتها، فتُعرَّف في `data` بـ `noupdate="1"`، تطبيقًا لقواعد الفصل 08:

**`custom-addons/hospital/data/hospital_specialty_data.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo noupdate="1">
    <record id="specialty_general" model="hospital.specialty">
        <field name="name">General Medicine</field>
    </record>
    <record id="specialty_cardiology" model="hospital.specialty">
        <field name="name">Cardiology</field>
    </record>
    <record id="specialty_pediatrics" model="hospital.specialty">
        <field name="name">Pediatrics</field>
    </record>
    <record id="specialty_dermatology" model="hospital.specialty">
        <field name="name">Dermatology</field>
    </record>
</odoo>
```

### الـ Menus

يُضاف إلى ملف الـ Menus، داخل الـ Element `<odoo>`، Element الـ Menu الخاص بالمواعيد:

**‏`custom-addons/hospital/views/hospital_menus.xml`** (الإضافات)

```xml
    <menuitem id="hospital_menu_appointment"
              name="Appointments"
              parent="hospital_menu_root"
              action="hospital_appointment_action"
              sequence="5"/>
```

أما الـ Menus الخاصة بالطبيب والتخصص فتُضاف في Project 3 بعد تعريف الـ Actions الخاصة بهما، لأن الإشارة في `action` إلى External ID غير موجود تُفشل تحميل الملف.

### الـ Manifest

يُضاف ملف البيانات بعد ملفات الـ Permissions، وملف Views الموعد قبل ملف الـ Menus الذي يشير إلى الـ Action المعرَّف فيه:

**‏`custom-addons/hospital/__manifest__.py`** (الـ Key `data`)

```python
"data": [
    "security/hospital_security.xml",
    "security/ir.access.csv",
    "data/hospital_specialty_data.xml",
    "views/hospital_patient_views.xml",
    "views/hospital_appointment_views.xml",
    "views/hospital_menus.xml",
],
```

ثم يُحدَّث الـ Module، فيظهر Menu Appointments في تطبيق Hospital.

---

## Summary

- الـ Many2one يُنشئ Column Foreign Key، والـ One2many جانبه العكسي ولا يُنشئ شيئًا، والـ Many2many يُنشئ Table وسيطًا.
- تنتهي أسماء الـ Many2one بـ `_id`، وأسماء الـ One2many والـ Many2many بـ `_ids`.
- ‏`ondelete` قرار يمس سلامة البيانات: `restrict` للـ Records ذات القيمة التاريخية، و`cascade` للـ Records التابعة، و`set null` للروابط الاختيارية.
- الـ One2many يحتاج Inverse Field من نوع Many2one في الـ Comodel.
- يولّد الـ ORM اسم الـ Table الوسيط للـ Many2many من اسمي الـ Tables الاثنين، ويلزم تحديده صراحةً عند وجود أكثر من علاقة Many2many بين الـ Models نفسها أو تجاوز الاسم الحد الأقصى للطول، ويحدده المقرر في الجهتين للوضوح.
- تُكتب الـ Relational Fields بالـ `Command` API في Python، وبالصيغة الرقمية المكافئة في XML.
- يُعرض الـ One2many داخل الـ Form قائمة مضمنة قابلة للتحرير، والـ Many2many Tags بـ `many2many_tags`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Relational Field | ‏Field يربط Record بـ Records من Model آخر |
| Comodel | الـ Model الذي يشير إليه الـ Relational Field |
| Many2one | ربط كل Record بـ Record واحد، ويُخزَّن Column Foreign Key |
| One2many | الجانب العكسي لـ Many2one، ولا يُخزَّن |
| Inverse Field | الـ Many2one الذي يعتمد عليه الـ One2many |
| Many2many | ربط عدة Records بعدة Records عبر Table وسيط |
| Relation Table | الـ Table الوسيط الذي يخزن علاقة Many2many |
| `ondelete` | سياسة التعامل مع الـ Records المرتبطة عند حذف الـ Record الذي تشير إليه |
| Command | تعليمة تحدد العملية المطلوبة على Relational Field عند الكتابة فيه |

---

## Review Questions

**1.** حدد نوع الـ Relational Field لكل علاقة: (أ) المريض وفصيلة دمه المعرّفة في Model مستقل، (ب) الموعد والخدمات المقدمة فيه حيث تُستخدم الخدمة في مواعيد كثيرة، (ج) الطبيب وساعات عمله الأسبوعية المسجلة سطرًا لكل يوم.

> [!success]- الإجابة
> - أ) Many2one في المريض: كل مريض فصيلة واحدة، والفصيلة لمرضى كثيرين.
> - ب) Many2many: الموعد فيه عدة خدمات، والخدمة تظهر في عدة مواعيد.
> - ج) One2many في الطبيب، يقابله Many2one في Model ساعات العمل: كل سطر يخص طبيبًا واحدًا.

**2.** ما الـ Columns أو الـ Tables التي يُنشئها الـ ORM للـ Fields التالية: `patient_id` في الموعد، و`appointment_ids` في المريض، و`specialty_ids` في الطبيب؟

> [!success]- الإجابة
> - ‏`patient_id`: Column في `hospital_appointment` بـ Foreign Key إلى `hospital_patient`.
> - ‏`appointment_ids`: لا شيء، فهو يقرأ من `patient_id` في Table المواعيد.
> - ‏`specialty_ids`: الـ Table الوسيط `hospital_doctor_hospital_specialty_rel`.

**3.** لماذا يأخذ `patient_id` في الموعد `ondelete="restrict"`، ويأخذ `appointment_id` في سطر الوصفة `ondelete="cascade"`؟

> [!success]- الإجابة
> الموعد Record طبي ومالي له قيمة مستقلة، فلا يجوز أن يُحذف بحذف المريض، و`restrict` يمنع حذف المريض ما دامت له مواعيد. أما سطر الوصفة فجزء من الموعد لا معنى له دونه، فيُحذف معه.

**4.** ما الفرق بين `Command.unlink(id)` و`Command.delete(id)` عند تطبيقهما على `specialty_ids` في طبيب؟

> [!success]- الإجابة
> ‏`unlink` يفك الربط بين الطبيب والتخصص فقط، فيبقى التخصص موجودًا ومرتبطًا بغيره. أما `delete` فيحذف التخصص نفسه من الـ Database، فيختفي من كل الأطباء.

**5.** أضاف مطور إلى الطبيب Field ثانيًا هو `secondary_specialty_ids = fields.Many2many("hospital.specialty")` دون تحديد الـ Table الوسيط. ما المشكلة التي ستظهر؟

> [!success]- الإجابة
> يولّد الـ ORM للـ Field الجديد اسم الـ Table نفسه المستخدم في `specialty_ids`، لأن الاسم يُشتق من اسمي الـ Tables الاثنين فقط. فتُخزَّن العلاقتان في Table واحد، ويظهر كل تخصص أساسي تخصصًا فرعيًا والعكس. الحل تحديد اسم Table مختلف للـ Field الجديد، مثل `hospital_doctor_secondary_specialty_rel`.

**6.** اكتب القيم التي تُمرَّر إلى `write` لاستبدال كل تخصصات طبيب بالتخصصين ذوي المعرفين `3` و`7`.

> [!success]- الإجابة
> ```python
> doctor.write({"specialty_ids": [Command.set([3, 7])]})
> ```

---

## Sources

- [Odoo 20 — ORM API: Relational Fields](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Server Framework 101: Relations Between Models](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/07_relations.html)
- [Odoo 20 — `odoo/orm/fields_relational.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/fields_relational.py)
- [Odoo 20 — `odoo/orm/commands.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/commands.py)

---

**Previous:** [11 Actions Menus and Basic Views](11%20Actions%20Menus%20and%20Basic%20Views.md) · [Syllabus](../SYLLABUS.md) · **Next:** [Project 3 - Hospital Core Models](Project%203%20-%20Hospital%20Core%20Models.md)
