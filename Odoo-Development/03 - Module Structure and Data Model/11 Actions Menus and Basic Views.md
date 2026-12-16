---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 11 Actions, Menus and Basic Views

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#من الـ Menu إلى الشاشة|من الـ Menu إلى الشاشة]]
- [[#Window Action|Window Action]]
- [[#Menus|Menus]]
- [[#Views|Views]]
- [[#List View|List View]]
- [[#Form View|Form View]]
- [[#Search View|Search View]]
- [[#واجهة المرضى|واجهة المرضى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

أصبح لدى المشروع Model وPermissions، لكن المستخدم ما زال لا يملك طريقة للوصول إلى المرضى من الواجهة. يبني هذا الفصل هذه الطريقة من ثلاثة Components: **Menu** يضغط عليه المستخدم، و**Action** يحدد ما يُفتح، و**Views** تحدد كيف تُعرض البيانات.

وكما وضّح الفصل 03، لا يكتب مطور Odoo الواجهات بـ HTML، بل يصفها في ملفات XML تُحفظ في الـ Database، ويحولها الـ Web Client إلى شاشات تفاعلية. ولذلك فإن معظم عمل هذا الفصل وصفٌ لما يجب أن يظهر، لا برمجةٌ لطريقة إظهاره.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يشرح العلاقة بين الـ Menu والـ Action والـ View في فتح الشاشات.
2. يعرّف Window Action يحدد الـ Model وأنواع الـ Views وسلوكها الافتراضي.
3. يبني هرمية Menus لتطبيق، ويقيد ظهورها بالـ Groups.
4. يكتب List View وForm View وSearch View لـ Model.
5. يضيف Filters وGroup By إلى الـ Search View.

---

## من الـ Menu إلى الشاشة

```mermaid
graph LR
    M["Menu Item<br/>(ir.ui.menu)"] --> A["Window Action<br/>(ir.actions.act_window)"]
    A --> V1["List View"]
    A --> V2["Form View"]
    A --> V3["Search View"]
    V1 & V2 & V3 --> MD[("hospital.patient")]
```

*الشكل 11.1: العلاقة بين الـ Menu والـ Action والـ Views.*

عندما يضغط المستخدم على Menu Item، ينفذ الـ Web Client الـ Action المرتبط به. والـ Action يحدد الـ Model وأنواع الـ Views المتاحة، فيطلب الـ Web Client تعريف هذه الـ Views من الـ Server، ثم يطلب البيانات ويعرضها.

---

## Window Action

الـ **Window Action** (`ir.actions.act_window`) هو النوع الأكثر استخدامًا من الـ Actions، ويفتح Model في الـ Views المحددة. ويُعرَّف بـ XML Record:

```xml
<record id="hospital_patient_action" model="ir.actions.act_window">
    <field name="name">Patients</field>
    <field name="res_model">hospital.patient</field>
    <field name="path">patients</field>
    <field name="view_mode">list,form</field>
    <field name="help" type="html">
        <p class="o_view_nocontent_smiling_face">
            Register your first patient
        </p>
    </field>
</record>
```

| الـ Field | الوظيفة |
|---|---|
| `name` | عنوان الشاشة |
| `res_model` | الـ Model الذي يُفتح |
| `view_mode` | أنواع الـ Views المتاحة مفصولة بفاصلة، والأول هو ما يُعرض افتراضيًا |
| `path` | جزء الـ URL الذي يظهر في المتصفح عند فتح الـ Action، مثل `/odoo/patients` |
| `domain` | شرط ثابت يقيد الـ Records المعروضة |
| `context` | قيم تؤثر في سلوك الشاشة، كالقيم الافتراضية والـ Filters المفعلة |
| `help` | محتوى يظهر عندما لا توجد Records |

### ‏`domain` و`context`

يقيد الـ `domain` الـ Records التي يعرضها الـ Action، ولا يستطيع المستخدم إزالته من الواجهة. فلو عُرِّف Action لعرض المرضى الذكور فقط، يُكتب:

```xml
<field name="domain">[('gender', '=', 'male')]</field>
```

وسيعرض الفصل 14 صياغة الـ Domains بالتفصيل.

أما الـ `context` فيحمل قيمًا تؤثر في سلوك الشاشة دون أن تقيد البيانات. ومن أكثر استخداماته:

```xml
<field name="context">{
    'search_default_filter_female': 1,
    'default_gender': 'female',
}</field>
```

| الـ Key | الأثر |
|---|---|
| `search_default_<filter_name>` | تفعيل Filter من الـ Search View عند فتح الشاشة، ويستطيع المستخدم إلغاءه |
| `default_<field_name>` | قيمة افتراضية للـ Field عند إنشاء Record من هذه الشاشة |

الفرق الجوهري بين الـ `domain` والـ Filter الافتراضي أن الأول قيد ثابت، والثاني اختيار مبدئي يملك المستخدم تغييره.

---

## Menus

تُعرَّف الـ Menus بالـ Element `<menuitem>`، وهو اختصار لإنشاء Record في `ir.ui.menu`. ويتكون الـ Menu الخاص بالتطبيق عادة من ثلاثة مستويات:

```xml
<!-- Root menu: appears in the apps menu -->
<menuitem id="hospital_menu_root"
          name="Hospital"
          web_icon="hospital,static/description/icon.png"
          sequence="10"
          groups="group_hospital_receptionist,group_hospital_doctor"/>

<!-- Section menu: appears in the top bar of the app -->
<menuitem id="hospital_menu_patients"
          name="Patients"
          parent="hospital_menu_root"
          sequence="10"/>

<!-- Action menu: opens the action -->
<menuitem id="hospital_menu_patient"
          name="Patients"
          parent="hospital_menu_patients"
          action="hospital_patient_action"
          sequence="10"/>
```

| الـ Attribute | الوظيفة |
|---|---|
| `id` | الـ External ID الخاص بالـ Menu |
| `name` | العنوان المعروض |
| `parent` | الـ Menu الأب، وغيابه يجعل الـ Menu تطبيقًا في الـ Main Menu |
| `action` | الـ Action الذي يُنفَّذ عند الضغط |
| `sequence` | ترتيب الـ Menu بين الـ Menus التي تشترك معه في الأب نفسه |
| `groups` | الـ Groups التي يظهر لها الـ Menu، مفصولة بفاصلة |
| `web_icon` | أيقونة التطبيق في الـ Main Menu، بالصيغة `module,path` |

الـ Menu الذي لا يملك المستخدم Permission رؤيته لا يظهر، والـ Menu الأب الذي لم يبقَ فيه أي Menu ظاهر لا يظهر أيضًا. وكما ذكر الفصل 10، فإن تقييد الـ Menus تحسين للواجهة وليس Permission أمنية.

---

## Views

الـ **View** (`ir.ui.view`) Record يحتوي تعريف XML لطريقة عرض Model. ولكل Model عدة Views من أنواع مختلفة:

```xml
<record id="hospital_patient_view_list" model="ir.ui.view">
    <field name="name">hospital.patient.list</field>
    <field name="model">hospital.patient</field>
    <field name="arch" type="xml">
        <list>
            <field name="name"/>
        </list>
    </field>
</record>
```

| الـ Field | المحتوى |
|---|---|
| `name` | اسم وصفي، والعرف أن يكون بالصيغة `model.type` |
| `model` | الـ Model الذي تعرضه الـ View |
| `arch` | تعريف الـ View، ويحدد الـ Element الجذر نوعها |

وتتبع أسماء الـ External IDs عرفًا شائعًا في الـ Modules القياسية: `<model>_view_<type>`، مثل `hospital_patient_view_list` و`hospital_patient_view_form`.

إذا لم يُعرَّف View من نوع معين، يولّد Odoo View افتراضيًا بسيطًا يعرض الـ Field المسمى `name` أو عددًا قليلًا من الـ Fields. وهو كافٍ للتجربة، لكنه لا يناسب الاستخدام الفعلي.

---

## List View

يعرض الـ **List View** الـ Records على شكل Rows في Table، ويُستخدم للتصفح والمقارنة والعمليات الجماعية.

```xml
<list>
    <field name="name"/>
    <field name="national_id"/>
    <field name="gender"/>
    <field name="birth_date" optional="show"/>
    <field name="blood_type" optional="hide"/>
</list>
```

| الـ Attribute | الأثر |
|---|---|
| `optional="show"` / `"hide"` | يستطيع المستخدم إظهار الـ Column أو إخفاءه، والقيمة تحدد حالته الافتراضية |
| `column_invisible="True"` | الـ Column محمَّل مع البيانات لكنه غير معروض |
| ‏`editable="bottom"` على الـ Element `<list>` | تعديل الـ Records وإضافتها داخل الـ Table مباشرة دون فتح الـ Form |
| `decoration-<style>` | تلوين الـ Row بحسب شرط، مثل `decoration-muted="not active"` |

> [!NOTE]
> اسم هذا الـ Element في Odoo 17 وما قبله كان `<tree>`، وتغير إلى `<list>` في Odoo 18. والأمثلة المنشورة لإصدارات سابقة تستخدم الاسم القديم.

---

## Form View

يعرض الـ **Form View** Record واحدًا للعرض والتعديل. وله بنية متعارف عليها تتبعها كل شاشات Odoo:

```xml
<form>
    <header>
        <!-- Workflow buttons and status bar (chapter 17) -->
    </header>
    <sheet>
        <div class="oe_title">
            <h1><field name="name" placeholder="Patient Name"/></h1>
        </div>
        <group>
            <group string="Identity">
                <field name="national_id"/>
                <field name="birth_date"/>
            </group>
            <group string="Medical">
                <field name="blood_type"/>
            </group>
        </group>
        <notebook>
            <page string="Notes" name="notes">
                <field name="note"/>
            </page>
        </notebook>
    </sheet>
</form>
```

| الـ Element | الوظيفة |
|---|---|
| `<header>` | شريط أعلى الـ Form للأزرار وحالة الـ Record |
| `<sheet>` | الإطار الذي يحتوي محتوى الـ Record |
| `<div class="oe_title">` | منطقة العنوان، ويوضع فيها الـ Field الرئيسي بخط كبير |
| `<group>` | يعرض الـ Fields بعناوينها في Columns. والـ `<group>` الذي يحتوي مجموعتين يقسم الشاشة إلى عمودين |
| ‏`<notebook>` و`<page>` | تبويبات للمحتوى الثانوي أو الطويل |

داخل `<group>` يُعرض كل Field بعنوانه تلقائيًا. أما خارجها، كما في منطقة العنوان، فيُعرض الـ Field دون عنوان، ويُستخدم `placeholder` لبيان المطلوب.

### Widgets

يحدد نوع الـ Field طريقة عرضه افتراضيًا، ويمكن تغييرها بالـ Attribute `widget`:

```xml
<field name="gender" widget="radio"/>
<field name="note" placeholder="Allergies, chronic conditions..."/>
```

وسيعرض الفصل 19 مزيدًا من الـ Widgets والـ Expressions التي تتحكم في ظهور الـ Fields.

---

## Search View

يحدد الـ **Search View** ما يمكن البحث فيه، والـ Filters الجاهزة، وخيارات التجميع:

```xml
<search>
    <field name="name"/>
    <field name="national_id"/>
    <separator/>
    <filter name="filter_male" string="Male" domain="[('gender', '=', 'male')]"/>
    <filter name="filter_female" string="Female" domain="[('gender', '=', 'female')]"/>
    <separator/>
    <filter name="filter_archived" string="Archived" domain="[('active', '=', False)]"/>
    <filter name="group_gender" string="Gender" context="{'group_by': 'gender'}"/>
    <filter name="group_blood_type" string="Blood Type" context="{'group_by': 'blood_type'}"/>
</search>
```

| الـ Element | الوظيفة |
|---|---|
| `<field>` | يُقترح في البحث عند الكتابة في شريط البحث |
| ‏`<filter>` مع `domain` | ‏Filter جاهز يضغط عليه المستخدم |
| ‏`<filter>` مع `context="{'group_by': ...}"` | خيار تجميع للـ Records بحسب Field |
| `<separator/>` | يفصل بين مجموعات الـ Filters |

ولموقع الـ `<separator/>` أثر في المنطق: الـ Filters في المجموعة الواحدة تُدمج بـ OR، والمجموعات المختلفة تُدمج بـ AND. فاختيار Male وFemale معًا يعرض الجنسين، واختيار Male وArchived يعرض المرضى الذكور المؤرشفين.

والاسم `name` على الـ Filter هو ما يُشار إليه في الـ Context بالـ Key `search_default_<name>`.

---

## واجهة المرضى

تجمع هذه الملفات ما سبق في واجهة كاملة للمرضى.

**`custom-addons/hospital/views/hospital_patient_views.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="hospital_patient_view_list" model="ir.ui.view">
        <field name="name">hospital.patient.list</field>
        <field name="model">hospital.patient</field>
        <field name="arch" type="xml">
            <list decoration-muted="not active">
                <field name="name"/>
                <field name="national_id"/>
                <field name="gender"/>
                <field name="birth_date" optional="show"/>
                <field name="blood_type" optional="hide"/>
                <field name="active" column_invisible="True"/>
            </list>
        </field>
    </record>

    <record id="hospital_patient_view_form" model="ir.ui.view">
        <field name="name">hospital.patient.form</field>
        <field name="model">hospital.patient</field>
        <field name="arch" type="xml">
            <form>
                <sheet>
                    <widget name="web_ribbon" text="Archived" bg_color="text-bg-danger" invisible="active"/>
                    <div class="oe_title">
                        <h1><field name="name" placeholder="Patient Name"/></h1>
                    </div>
                    <group>
                        <group string="Identity" name="identity">
                            <field name="national_id"/>
                            <field name="birth_date"/>
                            <field name="gender" widget="radio"/>
                        </group>
                        <group string="Medical" name="medical">
                            <field name="blood_type"/>
                            <field name="registration_date"/>
                            <field name="active" invisible="1"/>
                        </group>
                    </group>
                    <notebook>
                        <page string="Notes" name="notes">
                            <field name="note" placeholder="Allergies, chronic conditions..."/>
                        </page>
                    </notebook>
                </sheet>
            </form>
        </field>
    </record>

    <record id="hospital_patient_view_search" model="ir.ui.view">
        <field name="name">hospital.patient.search</field>
        <field name="model">hospital.patient</field>
        <field name="arch" type="xml">
            <search>
                <field name="name"/>
                <field name="national_id"/>
                <separator/>
                <filter name="filter_male" string="Male" domain="[('gender', '=', 'male')]"/>
                <filter name="filter_female" string="Female" domain="[('gender', '=', 'female')]"/>
                <separator/>
                <filter name="filter_archived" string="Archived" domain="[('active', '=', False)]"/>
                <filter name="group_gender" string="Gender" context="{'group_by': 'gender'}"/>
                <filter name="group_blood_type" string="Blood Type" context="{'group_by': 'blood_type'}"/>
            </search>
        </field>
    </record>

    <record id="hospital_patient_action" model="ir.actions.act_window">
        <field name="name">Patients</field>
        <field name="res_model">hospital.patient</field>
        <field name="path">patients</field>
        <field name="view_mode">list,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">
                Register your first patient
            </p>
        </field>
    </record>
</odoo>
```

**`custom-addons/hospital/views/hospital_menus.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <menuitem id="hospital_menu_root"
              name="Hospital"
              web_icon="hospital,static/description/icon.png"
              sequence="10"
              groups="group_hospital_receptionist,group_hospital_doctor"/>

    <menuitem id="hospital_menu_patients"
              name="Patients"
              parent="hospital_menu_root"
              sequence="10"/>

    <menuitem id="hospital_menu_patient"
              name="Patients"
              parent="hospital_menu_patients"
              action="hospital_patient_action"
              sequence="10"/>
</odoo>
```

وفي الـ Manifest تُضاف الملفات بعد ملفات الـ Permissions، والـ Menus في النهاية:

```python
"data": [
    "security/hospital_security.xml",
    "security/ir.access.csv",
    "views/hospital_patient_views.xml",
    "views/hospital_menus.xml",
],
```

يضيف الملف عنصرين لم يُشرحا في الأمثلة السابقة:

- ‏`<widget name="web_ribbon" .../>` يعرض شريطًا مائلًا (Ribbon) في زاوية الـ Form، نصه في الـ Attribute `text` ولونه في `bg_color`.
- الـ Attribute `invisible` تأخذ Expression يُقيَّم على الـ Record الحالي، فالقيمة `invisible="active"` تخفي الـ Ribbon ما دام الـ Record نشطًا، والقيمة `invisible="1"` تخفي الـ Element دائمًا. وسيعرض الفصل 19 هذه الـ Expressions بالتفصيل.

بعد تحديث الـ Module، يظهر تطبيق Hospital في الـ Main Menu للمستخدم `admin`، ويفتح قائمة المرضى. ويظهر الـ Ribbon المسمى Archived على المرضى المؤرشفين، ويُخفى الـ Field المسمى `active` لأن الأرشفة تتم من قائمة **Actions** في الـ Form.

![Patient Form View](../assets/screenshots/11-actions-menus-and-basic-views-1.png)

*الشكل 11.2: الـ Form View الخاصة بالمريض.*

> [!TIP]
> مع تشغيل الـ Server بالخيار `--dev=xml`، تُقرأ الـ Views من الملفات مباشرة، فيظهر أي تعديل على ترتيب الـ Fields أو الـ Filters بإعادة تحميل الصفحة. لكن إضافة View أو Action أو Menu جديد تحتاج دائمًا إلى تحديث الـ Module.

---

## Summary

- يفتح الـ Menu Item Action، ويحدد الـ Action الـ Model والـ Views، وتحدد الـ Views طريقة العرض.
- يحدد الـ Window Action الـ `res_model` والـ `view_mode`، ويقيد البيانات بـ `domain` ويضبط السلوك بـ `context`.
- تُبنى الـ Menus بالـ Element `<menuitem>` في ثلاثة مستويات، ويُقيَّد ظهورها بالـ Attribute `groups`.
- الـ List View للتصفح، والـ Form View لـ Record واحد ببنية `header` و`sheet` و`group` و`notebook`، والـ Search View للبحث والـ Filters والتجميع.
- الـ Filters في المجموعة الواحدة تُدمج بـ OR، والمجموعات المختلفة بـ AND.
- الـ Element `<list>` حل محل `<tree>` منذ Odoo 18.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Action | Record يحدد ما يحدث عند تنفيذه، كفتح شاشة |
| Window Action | ‏Action يفتح Model في Views محددة (`ir.actions.act_window`) |
| Menu Item | Element لـ Menu يفتح Action أو يحتوي Menus فرعية (`ir.ui.menu`) |
| View | تعريف XML لطريقة عرض Model (`ir.ui.view`) |
| `view_mode` | أنواع الـ Views المتاحة في الـ Action وترتيبها |
| `arch` | الـ Field الذي يحتوي تعريف XML للـ View |
| List View | عرض الـ Records على شكل Rows في Table |
| Form View | عرض Record واحد وتعديله |
| Search View | تعريف البحث والـ Filters والتجميع |
| Filter | شرط جاهز في الـ Search View يفعّله المستخدم |
| Group By | تجميع الـ Records بحسب قيمة Field |
| Widget | Component يحدد طريقة عرض الـ Field وتحريره |

---

## Review Questions

**1.** فشل تحديث الـ Module برسالة تفيد بأن الـ External ID الخاص بالـ Action المشار إليه في أحد الـ Menus غير موجود. ما الذي تراجعه في الـ Manifest أولًا؟

> [!success]- الإجابة
> ترتيب الملفات في الـ Key `data`. إذا حُمِّل ملف الـ Menus قبل الملف الذي يعرّف الـ Action، يفشل التثبيت أو التحديث لأن الـ Action لم يُنشأ بعد. ويُراجع أيضًا أن الـ External ID في الـ Attribute `action` مطابق للمعرّف في ملف الـ Views.

**2.** بافتراض أن الـ Search View يحتوي Filter باسم `filter_active` يعرض المرضى النشطين، ما الفرق بين الحالتين التاليتين في Action يعرض المرضى؟

```xml
<field name="domain">[('active', '=', True)]</field>
```

```xml
<field name="context">{'search_default_filter_active': 1}</field>
```

> [!success]- الإجابة
> الأول قيد ثابت لا يستطيع المستخدم إزالته، فلا يرى المرضى المؤرشفين من هذه الشاشة أبدًا. والثاني يفعّل Filter من الـ Search View عند الفتح، ويستطيع المستخدم إلغاءه لرؤية بقية الـ Records.

**3.** في الـ Search View الخاص بالمرضى، فعّل المستخدم الـ Filters المسماة Male وFemale وArchived معًا. ما الـ Records التي تظهر؟

> [!success]- الإجابة
> المرضى المؤرشفون من الجنسين. الـ Filters المسماة Male وFemale في مجموعة واحدة فيُدمجان بـ OR، والـ Filter المسمى Archived في مجموعة أخرى فيُدمج معهما بـ AND.

**4.** أُخفي تطبيق Hospital عن موظفي المحاسبة بإزالة الـ Group الخاص بهم من الـ Attribute `groups` على الـ Root Menu. هل يمنعهم ذلك من قراءة بيانات المرضى؟

> [!success]- الإجابة
> لا. إخفاء الـ Menu تحسين للواجهة، والـ Permission الفعلية تحددها الـ Access Records. إذا لم يملك الـ Group الخاص بهم Permission على `hospital.patient` فلن يستطيعوا القراءة، وإذا ملكها فإنهم يستطيعون القراءة عبر الـ API أو أي شاشة أخرى.

**5.** يريد مطور أن يفتح زر "مريضة جديدة" شاشة الإنشاء والجنس محدد مسبقًا. ما الـ Key الذي يضعه في الـ Context؟

> [!success]- الإجابة
> ‏`{'default_gender': 'female'}`. الـ Keys التي تبدأ بـ `default_` تحدد القيم الافتراضية للـ Fields عند إنشاء Record.

**6.** نقل مطور مثالًا من مدونة يستخدم الـ Element `<tree>` إلى Module على Odoo 20، ففشل تحميل الـ View. ما السبب؟

> [!success]- الإجابة
> الـ Element `<tree>` استُبدل بـ `<list>` منذ Odoo 18، فالمثال مكتوب لإصدار سابق. يجب تغيير اسم الـ Element إلى `<list>`.

---

## Sources

- [Odoo 20 — Actions](https://www.odoo.com/documentation/20.0/developer/reference/backend/actions.html)
- [Odoo 20 — View Architectures](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html)
- [Odoo 20 — View Records](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_records.html)
- [Odoo 20 — Server Framework 101: Finally, Some UI To Play With](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/05_firstui.html)
- [Odoo 20 — Server Framework 101: Basic Views](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/06_basicviews.html)

---

**Previous:** [10 Access Rights](10%20Access%20Rights.md) · [Syllabus](../SYLLABUS.md) · **Next:** [12 Relational Fields](12%20Relational%20Fields.md)
