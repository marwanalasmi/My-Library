---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: project
status: complete
---
# Project 3 — Hospital Core Models

## Table of Contents

- [[#Overview|Overview]]
- [[#Requirements|Requirements]]
- [[#Deliverables|Deliverables]]
- [[#Success Criteria|Success Criteria]]
- [[#Reference Solution|Reference Solution]]

---

## Overview

يُكمل هذا المشروع الـ Module المسمى `hospital` بما بنته فصول الباب 3: الـ Models الخمسة، والـ Permissions الخاصة بها، وواجهاتها، والـ Menus الخاصة بها. وفي نهايته يستطيع كل دور في المستشفى استخدام النظام بحسب الـ Permissions الخاصة به، وإن كان منطق العمل، كمنع تعارض المواعيد، لم يُبنَ بعد.

| الجزء | يعتمد على |
|---|---|
| بنية الـ Module والـ Manifest | الفصل 07 |
| الـ Models والـ Fields | الفصلان 09 و12 |
| الـ Permissions | الفصل 10 |
| الواجهات والـ Menus | الفصل 11 |

---

## Requirements

### 1. الـ Models

الـ Models الخمسة كما عرّفها الفصلان 09 و12: `hospital.patient` و`hospital.specialty` و`hospital.doctor` و`hospital.appointment` و`hospital.prescription.line`.

### 2. الواجهات

| الـ Model | الـ Views المطلوبة |
|---|---|
| المريض | ‏List وForm وSearch، مع تبويب في الـ Form يعرض مواعيد المريض للقراءة |
| الطبيب | ‏List وForm وSearch، مع عرض التخصصات Tags وFilter للتجميع حسب التخصص |
| التخصص | ‏List قابلة للتحرير داخل الـ Table، دون Form |
| الموعد | ‏List وForm وSearch كما في الفصل 12 |

### 3. الـ Menus

```text
Hospital
├── Appointments
├── Patients
│   ├── Patients
│   └── Doctors
└── Configuration          (Manager only)
    └── Specialties
```

### 4. الـ Permissions

ملف `ir.access.csv` يغطي الـ Models الخمسة للأدوار الثلاثة، كما حدده الفصلان 10 و12.

### 5. اختبار الأدوار

أنشئ من **Settings ‣ Users** ثلاثة مستخدمين للاختبار: `reception`، و`doctor`، و`manager`، وأسند كلًا منهم إلى الـ Group المناسب من Row Hospital في تبويب Access Rights، كما في الفصل 10. ثم سجّل الدخول بكل حساب في نافذة خاصة في المتصفح، واملأ جدول التحقق التالي بالنتيجة الفعلية:

| العملية | Receptionist | Doctor | Manager |
|---|---|---|---|
| إنشاء مريض | | | |
| حذف مريض | | | |
| إنشاء موعد | | | |
| إضافة سطر وصفة إلى موعد | | | |
| رؤية Menu Configuration | | | |
| إنشاء تخصص | | | |

---

## Deliverables

- الـ Module المسمى `hospital` في الـ Repository، مع Commit لكل جزء.
- ملف `docs/access-matrix.md` يحتوي جدول التحقق بعد ملئه، مع أي اختلاف بين المتوقع والفعلي وسببه.
- بيانات تجريبية مُدخلة يدويًا: ثلاثة تخصصات، وثلاثة أطباء، وخمسة مرضى، وخمسة مواعيد على الأقل.

---

## Success Criteria

- [ ] يُثبَّت الـ Module على Database جديدة دون `ERROR` أو `WARNING` في الـ Logs.
- [ ] كل Model له Access Record لكل دور يحتاجه، ولا يملك أي دور Permission تزيد على ما حدده التصميم.
- [ ] نتائج جدول التحقق مطابقة للـ Permissions المصممة.
- [ ] لا يمكن حذف مريض له مواعيد، ويُحذف سطر الوصفة بحذف الموعد.
- [ ] تظهر التخصصات Tags في شاشة الطبيب، ويعمل التجميع حسب التخصص.
- [ ] يعرض تبويب المواعيد في شاشة المريض مواعيده فقط.

---

## Reference Solution

> [!success]- جدول التحقق المتوقع
> | العملية | Receptionist | Doctor | Manager |
> |---|---|---|---|
> | إنشاء مريض | ✅ | ❌ | ✅ |
> | حذف مريض | ❌ | ❌ | ✅ (إذا لم تكن له مواعيد) |
> | إنشاء موعد | ✅ | ❌ | ✅ |
> | إضافة سطر وصفة إلى موعد | ❌ | ✅ | ✅ |
> | رؤية Menu Configuration | ❌ | ❌ | ✅ |
> | إنشاء تخصص | ❌ | ❌ | ✅ |
>
> يرى الطبيب في هذه المرحلة كل المواعيد، لا مواعيده فقط. وتقييده بمواعيده موضوع الفصل 25.

> [!success]- `__manifest__.py`
> ```python
> {
>     "name": "Hospital Management",
>     "summary": "Patients, doctors and appointments",
>     "version": "20.0.1.0.0",
>     "category": "Services",
>     "author": "Your Name",
>     "website": "https://github.com/your-account/odoo-hospital",
>     "license": "LGPL-3",
>     "depends": ["base"],
>     "data": [
>         "security/hospital_security.xml",
>         "security/ir.access.csv",
>         "data/hospital_specialty_data.xml",
>         "views/hospital_patient_views.xml",
>         "views/hospital_doctor_views.xml",
>         "views/hospital_specialty_views.xml",
>         "views/hospital_appointment_views.xml",
>         "views/hospital_menus.xml",
>     ],
>     "demo": [
>         "demo/hospital_demo.xml",
>     ],
>     "application": True,
> }
> ```

> [!success]- `views/hospital_doctor_views.xml`
> ```xml
> <?xml version="1.0" encoding="utf-8"?>
> <odoo>
>     <record id="hospital_doctor_view_list" model="ir.ui.view">
>         <field name="name">hospital.doctor.list</field>
>         <field name="model">hospital.doctor</field>
>         <field name="arch" type="xml">
>             <list>
>                 <field name="name"/>
>                 <field name="specialty_ids" widget="many2many_tags"/>
>                 <field name="user_id" optional="show"/>
>             </list>
>         </field>
>     </record>
>
>     <record id="hospital_doctor_view_form" model="ir.ui.view">
>         <field name="name">hospital.doctor.form</field>
>         <field name="model">hospital.doctor</field>
>         <field name="arch" type="xml">
>             <form>
>                 <sheet>
>                     <widget name="web_ribbon" text="Archived" bg_color="text-bg-danger" invisible="active"/>
>                     <div class="oe_title">
>                         <h1><field name="name" placeholder="Doctor Name"/></h1>
>                     </div>
>                     <group>
>                         <group>
>                             <field name="specialty_ids" widget="many2many_tags"/>
>                             <field name="user_id"/>
>                             <field name="active" invisible="1"/>
>                         </group>
>                     </group>
>                     <notebook>
>                         <page string="Appointments" name="appointments">
>                             <field name="appointment_ids" readonly="1">
>                                 <list>
>                                     <field name="name"/>
>                                     <field name="start"/>
>                                     <field name="patient_id"/>
>                                     <field name="state"/>
>                                 </list>
>                             </field>
>                         </page>
>                     </notebook>
>                 </sheet>
>             </form>
>         </field>
>     </record>
>
>     <record id="hospital_doctor_view_search" model="ir.ui.view">
>         <field name="name">hospital.doctor.search</field>
>         <field name="model">hospital.doctor</field>
>         <field name="arch" type="xml">
>             <search>
>                 <field name="name"/>
>                 <field name="specialty_ids"/>
>                 <filter name="filter_archived" string="Archived" domain="[('active', '=', False)]"/>
>                 <filter name="group_specialty" string="Specialty" context="{'group_by': 'specialty_ids'}"/>
>             </search>
>         </field>
>     </record>
>
>     <record id="hospital_doctor_action" model="ir.actions.act_window">
>         <field name="name">Doctors</field>
>         <field name="res_model">hospital.doctor</field>
>         <field name="path">doctors</field>
>         <field name="view_mode">list,form</field>
>     </record>
> </odoo>
> ```

> [!success]- `views/hospital_specialty_views.xml`
> ```xml
> <?xml version="1.0" encoding="utf-8"?>
> <odoo>
>     <record id="hospital_specialty_view_list" model="ir.ui.view">
>         <field name="name">hospital.specialty.list</field>
>         <field name="model">hospital.specialty</field>
>         <field name="arch" type="xml">
>             <list editable="bottom">
>                 <field name="name"/>
>                 <field name="active" widget="boolean_toggle"/>
>             </list>
>         </field>
>     </record>
>
>     <record id="hospital_specialty_action" model="ir.actions.act_window">
>         <field name="name">Specialties</field>
>         <field name="res_model">hospital.specialty</field>
>         <field name="view_mode">list</field>
>         <field name="context">{'active_test': False}</field>
>     </record>
> </odoo>
> ```
>
> الـ Key `active_test` بقيمة `False` في الـ Context يعرض الـ Records المؤرشفة مع النشطة، فيستطيع المدير إعادة تفعيل تخصص من القائمة نفسها. وسيشرح الفصل 15 هذا الـ Key.

> [!success]- تبويب المواعيد في Form المريض
> يُضاف داخل `<notebook>` في `hospital_patient_view_form`:
>
> ```xml
> <page string="Appointments" name="appointments">
>     <field name="appointment_ids" readonly="1">
>         <list>
>             <field name="name"/>
>             <field name="start"/>
>             <field name="doctor_id"/>
>             <field name="state"/>
>         </list>
>     </field>
> </page>
> ```
>
> ويُضاف `partner_id` إلى مجموعة Identity في الـ Form نفسها.

> [!success]- الـ Menus الخاصة بالطبيب والتخصص
> تُضاف إلى `views/hospital_menus.xml` بعد قائمة المواعيد التي أضافها الفصل 12:
>
> ```xml
>     <menuitem id="hospital_menu_doctor"
>               name="Doctors"
>               parent="hospital_menu_patients"
>               action="hospital_doctor_action"
>               sequence="20"/>
>
>     <menuitem id="hospital_menu_configuration"
>               name="Configuration"
>               parent="hospital_menu_root"
>               sequence="99"
>               groups="group_hospital_manager"/>
>
>     <menuitem id="hospital_menu_specialty"
>               name="Specialties"
>               parent="hospital_menu_configuration"
>               action="hospital_specialty_action"
>               sequence="10"/>
> ```
>
> ‏Menu Configuration مقيد بالمدير، لأن إدارة التخصصات من الـ Permissions الخاصة به وحده.

---

**Previous:** [12 Relational Fields](12%20Relational%20Fields.md) · [Syllabus](../SYLLABUS.md) · **Next:** [13 The ORM and Recordsets](../04%20-%20ORM%20and%20Business%20Logic/13%20The%20ORM%20and%20Recordsets.md)
