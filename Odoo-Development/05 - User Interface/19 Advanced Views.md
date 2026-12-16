---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 5
kind: chapter
status: complete
---
# 19 Advanced Views

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Kanban View|Kanban View]]
- [[#Calendar View|Calendar View]]
- [[#Pivot View|Pivot View]]
- [[#Graph View|Graph View]]
- ‏[[#‏List View المتقدم|List View المتقدم]]
- [[#Widgets|Widgets]]
- [[#Field-level Visibility|Field-level Visibility]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

عرض الفصل 11 الـ Views الأساسية الثلاثة: List وForm وSearch. وهي كافية لإدخال البيانات وتصفحها، لكن المستخدمين في المؤسسة يحتاجون إلى طرق أخرى للنظر إلى البيانات نفسها: موظف الاستقبال يحتاج إلى رؤية مواعيد اليوم على جدول زمني، والطبيب يحتاج إلى بطاقات تعرض حالة كل موعد، والمدير يحتاج إلى تحليل أعداد المواعيد حسب الطبيب والشهر.

يعرض هذا الفصل أربعة أنواع إضافية من الـ Views: Kanban وCalendar وPivot وGraph، ثم إمكانات متقدمة في الـ List View، والـ Widgets الأكثر استخدامًا. وكلها تعرض بيانات الـ Model نفسها دون أي تغيير في Python.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يختار نوع الـ View المناسب لحاجة كل مستخدم.
2. يبني Kanban View ببطاقة مخصصة وتجميع افتراضي.
3. يبني Calendar View يعرض الـ Records الزمنية ويتيح إنشاءها وتعديلها.
4. يبني Pivot View وGraph View لتحليل البيانات بأبعاد ومقاييس محددة.
5. يستخدم الـ Widgets والـ Expressions الديناميكية لتحسين عرض الـ Fields.

---

## Kanban View

يعرض الـ **Kanban View** الـ Records بطاقات، مجمعة غالبًا في Columns بحسب Field، كالحالة أو المرحلة. ويناسب العمليات التي تمر بمراحل، إذ يرى المستخدم توزيع الـ Records بين المراحل بنظرة واحدة، وينقل الـ Record بين الـ Columns بالسحب.

```xml
<kanban default_group_by="state" sample="1">
    <field name="state"/>
    <templates>
        <t t-name="card">
            <field name="name" class="fw-bold fs-5"/>
            <field name="patient_id"/>
            <div class="d-flex justify-content-between">
                <field name="start"/>
                <field name="priority" widget="priority"/>
            </div>
            <field name="doctor_id" class="text-muted"/>
        </t>
    </templates>
</kanban>
```

| الـ Element أو الـ Attribute | الوظيفة |
|---|---|
| ‏`<templates>` و`<t t-name="card">` | Template البطاقة، ويُكتب بـ HTML وQWeb، وهو محرك الـ Templates الذي يعرضه الفصل 21 |
| ‏`<field>` داخل البطاقة | عرض قيمة Field، مع إمكانية الـ Widgets والـ Classes |
| ‏`<field>` خارج الـ Template | تحميل Field يحتاجه الـ Template في الـ Expressions دون عرضه |
| `default_group_by` | الـ Field الذي تُجمع البطاقات بحسبه افتراضيًا |
| `sample="1"` | عرض بيانات نموذجية رمادية حين لا توجد Records، لتوضيح شكل الشاشة |
| `quick_create="false"` | إلغاء الإنشاء السريع من أعلى الـ Column |

وتُكتب البطاقة بـ Classes من **Bootstrap**، كـ `fw-bold` و`d-flex` و`text-muted`، وهي CSS Library يعتمد عليها الـ Web Client. ولذلك يحتاج بناء بطاقات أكثر تعقيدًا إلى معرفة أساسيات HTML وCSS التي وردت ضمن المتطلبات المرحلية في الفصل 00.

> [!NOTE]
> تغيرت بنية Template الـ Kanban في Odoo 18، فأصبح الـ Template `card` بدل `kanban-box`. والأمثلة المكتوبة لإصدارات سابقة تستخدم البنية القديمة.

### السحب بين الـ Columns

عند التجميع بـ Field من نوع Selection أو Many2one، يستطيع المستخدم سحب البطاقة إلى Column آخر، فيُكتب الـ Field بالقيمة الجديدة. وهذا يعني أن السحب يغير `state` مباشرة بـ `write`، متجاوزًا Methods الانتقال التي بناها الفصل 18 وقواعدها.

ولذلك يُمنع السحب عندما يكون الـ Field يمثل حالة لها قواعد انتقال:

```xml
<kanban default_group_by="state" records_draggable="false">
```

أما عندما يكون التجميع بـ Field حر، كالطبيب المسؤول عن متابعة، فالسحب مناسب ومفيد.

---

## Calendar View

يعرض الـ **Calendar View** الـ Records التي لها تاريخ على تقويم، بمقاييس اليوم والأسبوع والشهر:

```xml
<calendar date_start="start" date_stop="end" color="doctor_id"
          mode="week" event_open_popup="1" quick_create="0">
    <field name="patient_id"/>
    <field name="doctor_id" filters="1"/>
    <field name="state"/>
</calendar>
```

| الـ Attribute | الوظيفة |
|---|---|
| `date_start` | الـ Field الذي يحدد بداية الـ Event، وهو إلزامي |
| `date_stop` | الـ Field الذي يحدد نهايته |
| `all_day` | ‏Field من نوع Boolean يحدد الـ Events التي تشغل اليوم كاملًا |
| `color` | ‏Field تُلوَّن الـ Events بحسب قيمته |
| `mode` | المقياس الافتراضي: `day` أو `week` أو `month` |
| `event_open_popup` | فتح الـ Event في نافذة منبثقة بدل الانتقال إلى الـ Form |
| `quick_create` | إنشاء الـ Event بكتابة اسمه فقط عند النقر على التقويم |

الـ Fields داخل الـ Element تُعرض في بطاقة الـ Event، والـ Attribute `filters="1"` على Field تضيف قائمة جانبية لتصفية الـ Events بحسب قيمه، كعرض مواعيد طبيب معين.

ويتيح التقويم إنشاء موعد بتحديد فترة، وتغيير وقته بالسحب، وتغيير مدته بتمديد الـ Event. وكل ذلك يمر عبر `create` و`write`، فيخضع لـ Constraint التعارض الذي بناه الفصل 17. فإذا سحب موظف الاستقبال موعدًا إلى وقت متعارض، تظهر رسالة الـ Constraint ويعود الـ Event إلى مكانه.

وأُلغي `quick_create` في المثال، لأن الموعد يحتاج إلى مريض وطبيب، ولا يكفي اسمه لإنشائه.

---

## Pivot View

يعرض الـ **Pivot View** Table تحليليًا يجمع الـ Records في Rows وColumns بحسب أبعاد، ويحسب مقاييس لكل خلية:

```xml
<pivot sample="1">
    <field name="doctor_id" type="row"/>
    <field name="start" interval="month" type="col"/>
    <field name="duration" type="measure"/>
</pivot>
```

| `type` | الدور |
|---|---|
| `row` | بُعد في الـ Rows |
| `col` | بُعد في الـ Columns |
| `measure` | مقياس يُحسب لكل خلية |

ويُضاف عدد الـ Records (Count) مقياسًا تلقائيًا. وتحدد `interval` تجميع التواريخ: `day` أو `week` أو `month` أو `quarter` أو `year`. ويستطيع المستخدم بعد فتح الـ View تغيير الأبعاد والمقاييس، وتوسيع الـ Rows إلى مستويات فرعية، وتصدير الجدول إلى Excel.

وتعتمد الـ Pivot View على التجميع في الـ Database عبر الـ Method المسماة `_read_group` التي عرضها الفصل 13. ولذلك لا يظهر فيها إلا الـ Stored Fields، وهو أحد أسباب تخزين بعض الـ Computed Fields كما شرح الفصل 16.

### Aggregator

يحدد الـ Field طريقة تجميعه في الـ Pivot والـ Graph والـ List المجمعة بالـ Attribute `aggregator`:

```python
duration = fields.Float(..., aggregator="sum")
patient_age = fields.Integer(related="patient_id.age", aggregator="avg")
```

والقيمة الافتراضية للأنواع الرقمية `sum`. لكن بعض القيم لا معنى لجمعها، كالعمر، فيُحدد لها `avg` أو `max`.

---

## Graph View

يعرض الـ **Graph View** البيانات رسمًا بيانيًا من ثلاثة أنواع: أعمدة، وخطوط، ودائرة.

```xml
<graph type="bar" stacked="1" sample="1">
    <field name="doctor_id"/>
    <field name="state"/>
</graph>
```

| الـ Attribute | الوظيفة |
|---|---|
| `type` | ‏`bar` أو `line` أو `pie` |
| `stacked` | تكديس الأعمدة بدل عرضها متجاورة |
| ‏`<field>` دون `type` | بُعد للتجميع، والأول هو المحور الأفقي |
| `<field type="measure">` | المقياس، والافتراضي عدد الـ Records |

ويُجمع الـ Pivot والـ Graph عادة في Action واحد خاص بالتحليل، منفصل عن Action الاستخدام اليومي، ويُتاح في Menu Reporting للمديرين.

---

## ‏List View المتقدم

### ‏Aggregates في الـ Columns

تعرض الـ Attribute `sum` أو `avg` على Column في الـ List مجموعه أو متوسطه أسفل الـ Table، ولكل مجموعة عند التجميع:

```xml
<field name="duration" widget="float_time" sum="Total"/>
```

### Decorations

تلوّن Attributes `decoration-*` الـ Row بحسب شرط:

```xml
<list decoration-info="state == 'draft'"
      decoration-success="state == 'done'"
      decoration-muted="state == 'cancelled'"
      decoration-bf="priority == '1'">
```

الأنماط المتاحة: `info` و`success` و`warning` و`danger` و`muted` و`bf` للخط العريض و`it` للمائل.

### Handle

يتيح الـ Widget المسمى `handle` على Field باسم `sequence` ترتيب الـ Records يدويًا بالسحب في القائمة، وهو السلوك الذي ذكره الفصل 09 للـ Field المحجوز `sequence`:

```xml
<field name="sequence" widget="handle"/>
```

---

## Widgets

| الـ Widget | النوع | العرض |
|---|---|---|
| `badge` | ‏Selection وMany2one | Tag ملون، ويقبل `decoration-*` |
| `statusbar` | Selection | شريط الحالة (الفصل 18) |
| `priority` | Selection | نجوم قابلة للضغط |
| `many2many_tags` | Many2many | Tags في سطر واحد |
| `boolean_toggle` | Boolean | Toggle Switch |
| `float_time` | Float | ساعات ودقائق |
| `progressbar` | ‏Float وInteger | شريط تقدم |
| ‏`phone` و`email` و`url` | Char | رابط قابل للضغط |
| `image` | Binary | صورة |
| `handle` | Integer | مقبض للترتيب بالسحب |
| `statinfo` | رقمي | رقم وعنوان في Smart Button |
| `radio` | ‏Selection وMany2one | أزرار اختيار |

ويقبل كثير منها خيارات عبر الـ Attribute `options`، مثل `options="{'no_create': True}"` على Many2one الذي عرضه الفصل 12.

---

## Field-level Visibility

### ‏`groups` على الـ Field في الـ View

تُخفي الـ Attribute `groups` على `<field>` داخل الـ View الـ Element عن غير المنتمين إلى الـ Groups المحددة:

```xml
<field name="doctor_note" groups="hospital.group_hospital_doctor"/>
```

وهذا تقييد للواجهة فقط: الـ Field يبقى قابلًا للقراءة عبر الـ API لمن يملك Permission القراءة على الـ Model. أما تقييد الـ Field نفسه على مستوى الـ ORM فيكون بالـ Attribute `groups` في تعريف الـ Field في Python، وهو ما يعرضه الفصل 25.

### ‏`column_invisible` و`invisible`

في الـ List View يُخفى الـ Column كله بـ `column_invisible`، لأن `invisible` تُقيَّم لكل Row على حدة فتخفي الخلية فقط:

```xml
<field name="doctor_id" column_invisible="context.get('default_doctor_id')"/>
```

يُخفي هذا الـ Expression الـ Column الخاص بالطبيب عندما تُفتح القائمة من شاشة طبيب معين، إذ لا معنى لتكراره في كل Row.

---

## تطبيق على المستشفى

### Priority

يُضاف إلى الموعد Field لتمييز الحالات العاجلة:

**‏`custom-addons/hospital/models/hospital_appointment.py`** (داخل الـ Class المسمى `HospitalAppointment`)

```python
priority = fields.Selection([("0", "Normal"), ("1", "Urgent")], default="0")
```

ويُعرض في Form الموعد بنجمة قابلة للضغط، بعد `doctor_id` في `custom-addons/hospital/views/hospital_appointment_views.xml`:

```xml
<field name="priority" widget="priority"/>
```

### الـ Views

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`** (الإضافات)

```xml
<record id="hospital_appointment_view_kanban" model="ir.ui.view">
    <field name="name">hospital.appointment.kanban</field>
    <field name="model">hospital.appointment</field>
    <field name="arch" type="xml">
        <kanban default_group_by="state" records_draggable="false" quick_create="false" sample="1">
            <templates>
                <t t-name="card">
                    <div class="d-flex justify-content-between">
                        <field name="name" class="fw-bold"/>
                        <field name="priority" widget="priority"/>
                    </div>
                    <field name="patient_id" class="fs-5"/>
                    <field name="start"/>
                    <field name="doctor_id" class="text-muted"/>
                </t>
            </templates>
        </kanban>
    </field>
</record>

<record id="hospital_appointment_view_calendar" model="ir.ui.view">
    <field name="name">hospital.appointment.calendar</field>
    <field name="model">hospital.appointment</field>
    <field name="arch" type="xml">
        <calendar date_start="start" date_stop="end" color="doctor_id"
                  mode="week" event_open_popup="1" quick_create="0">
            <field name="patient_id"/>
            <field name="doctor_id" filters="1"/>
            <field name="state"/>
        </calendar>
    </field>
</record>

<record id="hospital_appointment_view_pivot" model="ir.ui.view">
    <field name="name">hospital.appointment.pivot</field>
    <field name="model">hospital.appointment</field>
    <field name="arch" type="xml">
        <pivot sample="1">
            <field name="doctor_id" type="row"/>
            <field name="start" interval="month" type="col"/>
            <field name="duration" type="measure"/>
        </pivot>
    </field>
</record>

<record id="hospital_appointment_view_graph" model="ir.ui.view">
    <field name="name">hospital.appointment.graph</field>
    <field name="model">hospital.appointment</field>
    <field name="arch" type="xml">
        <graph type="bar" stacked="1" sample="1">
            <field name="doctor_id"/>
            <field name="state"/>
        </graph>
    </field>
</record>

<record id="hospital_appointment_action_analysis" model="ir.actions.act_window">
    <field name="name">Appointment Analysis</field>
    <field name="res_model">hospital.appointment</field>
    <field name="view_mode">pivot,graph</field>
</record>
```

ويُحدَّث `view_mode` في Action المواعيد الرئيسي `hospital_appointment_action` في الملف نفسه، فيفتح على التقويم:

```xml
<field name="view_mode">calendar,kanban,list,form</field>
```

ويُضاف Menu باسم Reporting تحت الـ Root Menu، مقيد بالمديرين، يفتح Action التحليل:

**`custom-addons/hospital/views/hospital_menus.xml`**

```xml
<menuitem id="hospital_menu_reporting"
          name="Reporting"
          parent="hospital_menu_root"
          action="hospital_appointment_action_analysis"
          sequence="50"
          groups="group_hospital_manager"/>
```

وتُضاف الـ Decorations والـ Aggregates إلى List المواعيد، باستبدال محتوى الـ `arch` في الـ List View الموجود في `hospital_appointment_views.xml`:

```xml
<list decoration-info="state == 'draft'"
      decoration-success="state == 'done'"
      decoration-muted="state == 'cancelled'"
      decoration-bf="priority == '1'">
    <field name="name"/>
    <field name="start"/>
    <field name="patient_id"/>
    <field name="doctor_id" column_invisible="context.get('default_doctor_id')"/>
    <field name="duration" widget="float_time" sum="Total" optional="show"/>
    <field name="priority" widget="priority" optional="show"/>
    <field name="state" widget="badge"
           decoration-info="state == 'draft'"
           decoration-success="state in ('confirmed', 'done')"
           decoration-muted="state == 'cancelled'"/>
</list>
```

![Appointments Calendar](../assets/screenshots/19-advanced-views-1.png)

*الشكل 19.1: الـ Calendar View للمواعيد بمقياس الأسبوع.*

![Appointments Pivot](../assets/screenshots/19-advanced-views-2.png)

*الشكل 19.2: الـ Pivot View للمواعيد بالأطباء والأشهر.*

---

## Summary

- لكل نوع View حاجة: Kanban للمراحل، وCalendar للمواعيد الزمنية، وPivot وGraph للتحليل.
- Template الـ Kanban يُكتب في `<t t-name="card">` بـ QWeb وBootstrap منذ Odoo 18.
- السحب في الـ Kanban يكتب الـ Field مباشرة، فيُمنع بـ `records_draggable="false"` عندما يمثل حالة لها قواعد.
- الـ Calendar يحتاج `date_start`، ويُحدد `date_stop` نهاية الـ Event، وتعديلاته تمر عبر `write` فتخضع للـ Constraints.
- الـ Pivot والـ Graph تعتمد على `_read_group`، فلا تعرض إلا الـ Stored Fields، وتحدد `aggregator` طريقة التجميع.
- الـ Decorations والـ Widgets والـ Aggregates تحسن عرض الـ List.
- ‏`groups` على `<field>` في الـ View يقيد الواجهة فقط.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Kanban View | عرض الـ Records بطاقات مجمعة في Columns |
| Card Template | Template البطاقة في الـ Kanban، ويُكتب بـ QWeb |
| Calendar View | عرض الـ Records الزمنية على تقويم |
| Pivot View | Table تحليلي بأبعاد ومقاييس |
| Graph View | رسم بياني للبيانات المجمعة |
| Dimension | ‏Field تُجمع الـ Records بحسبه في التحليل |
| Measure | قيمة رقمية تُحسب لكل مجموعة |
| Aggregator | طريقة تجميع الـ Field الرقمي، مثل `sum` و`avg` |
| Decoration | تلوين الـ Row أو الـ Element بحسب شرط |
| Bootstrap | CSS Library يعتمد عليها الـ Web Client |

---

## Review Questions

**1.** اختر نوع الـ View لكل حاجة: (أ) موظف استقبال يريد معرفة الأوقات الفارغة لطبيب هذا الأسبوع، (ب) مدير يريد مقارنة عدد المواعيد بين الأطباء لكل شهر، (ج) طبيب يريد رؤية مواعيده موزعة بحسب حالتها.

> [!success]- الإجابة
> - أ) Calendar View بمقياس الأسبوع مع تصفية الطبيب.
> - ب) Pivot View بالأطباء في الـ Rows والأشهر في الـ Columns.
> - ج) Kanban View مجمعة بحسب الحالة.

**2.** لماذا مُنع السحب في Kanban المواعيد المجمعة بحسب الحالة؟

> [!success]- الإجابة
> لأن السحب يكتب الـ Field المسمى `state` مباشرة بـ `write`، فيتجاوز Methods الانتقال وقواعدها، كمنع إنجاز موعد غير مؤكد. منع السحب يضمن أن تغيير الحالة يتم بالأزرار وحدها.

**3.** سحب موظف استقبال موعدًا في الـ Calendar إلى وقت يتداخل مع موعد آخر للطبيب نفسه. ماذا يحدث؟

> [!success]- الإجابة
> يُستدعى `write` على الموعد بالوقت الجديد، فيُفحص Constraint التعارض لأن `start` من الـ Fields المذكورة فيه. يُرفع `ValidationError`، فتظهر الرسالة ويعود الـ Event إلى وقته الأصلي.

**4.** أضاف مطور `patient_age` إلى الـ Pivot View مقياسًا، فلم يظهر في قائمة المقاييس. ما السبب؟

> [!success]- الإجابة
> ‏`patient_age` Related Field غير مخزن، والـ Pivot تعتمد على التجميع في الـ Database، فلا تعرض إلا الـ Stored Fields. ولأن العمر يتغير مع الزمن، فالأنسب تحليل الأعمار بـ Stored Field آخر، كفئة عمرية تُحسب عند إنشاء الموعد.

**5.** ما الفرق بين `invisible="1"` و`column_invisible="1"` على Field في List View؟

> [!success]- الإجابة
> ‏`invisible` يُقيَّم لكل Row ويخفي الخلية، فيبقى الـ Column بعنوانه ظاهرًا. أما `column_invisible` فيخفي الـ Column كله.

**6.** أُخفي `doctor_note` عن موظفي الاستقبال بالـ Attribute `groups` في الـ Form. هل يمنعهم ذلك من قراءة ملاحظات الأطباء؟

> [!success]- الإجابة
> لا. الـ Attribute في الـ View تقيد الواجهة فقط، ويبقى الـ Field قابلًا للقراءة عبر الـ API أو أي View أخرى لمن يملك Permission قراءة المواعيد. التقييد الفعلي يكون بالـ Attribute `groups` في تعريف الـ Field في Python.

---

## Sources

- [Odoo 20 — View Architectures](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html)
- [Odoo 20 — Server Framework 101: Add The Sprinkles](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/11_sprinkles.html)
- [Odoo 20 — `addons/event/views`](https://github.com/odoo/odoo/tree/20.0/addons/event/views)
- [Bootstrap — Utilities](https://getbootstrap.com/docs/5.3/utilities/api/)

---

**Previous:** [Project 4 - Appointment Lifecycle](../04%20-%20ORM%20and%20Business%20Logic/Project%204%20-%20Appointment%20Lifecycle.md) · [Syllabus](../SYLLABUS.md) · **Next:** [20 Wizards](20%20Wizards.md)
