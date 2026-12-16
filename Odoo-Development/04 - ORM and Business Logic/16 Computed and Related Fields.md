---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 16 Computed and Related Fields

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Computed Fields|Computed Fields]]
- [[#Dependencies|Dependencies]]
- ‏[[#‏Stored وNon-stored|Stored وNon-stored]]
- ‏[[#‏Inverse وSearch|Inverse وSearch]]
- [[#Editable Computed Fields|Editable Computed Fields]]
- [[#Related Fields|Related Fields]]
- [[#Onchange|Onchange]]
- [[#اختيار الأداة المناسبة|اختيار الأداة المناسبة]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

ليست كل البيانات في النظام مدخلة من المستخدم. فعمر المريض يُشتق من تاريخ ميلاده، ووقت انتهاء الموعد يُشتق من بدايته ومدته، وهاتف المريض موجود أصلًا في الـ Contact المرتبط به. وتخزين هذه القيم بإدخال يدوي يعرضها للتناقض مع مصادرها، وهو ما يناقض مبدأ الـ Single Source of Truth الذي عرضه الفصل 01.

يعرض هذا الفصل ثلاث أدوات لاشتقاق القيم: الـ **Computed Fields** التي تُحسب من Fields أخرى، والـ **Related Fields** التي تعرض قيمة من Record مرتبط، والـ **Onchange** الذي يستجيب لتعديلات المستخدم في الـ Form قبل الحفظ.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب Computed Field بـ Dependencies صحيحة وكاملة.
2. يختار بين التخزين وعدمه، ويقدّر أثر كل خيار في الأداء وفي البحث والتجميع.
3. يضيف إلى Computed Field إمكانية التعديل أو البحث عند الحاجة.
4. يعرّف Related Field ويحدد متى يُخزَّن.
5. يختار بين Computed Field والـ Onchange لكل حالة.

---

## Computed Fields

الـ **Computed Field** Field لا يُدخل المستخدم قيمته، بل تُحسب بـ Method تُحدَّد في الـ Attribute `compute`:

```python
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    # ...

    age = fields.Integer(compute="_compute_age")

    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.birth_date:
                patient.age = relativedelta(today, patient.birth_date).years
            else:
                patient.age = 0
```

قواعد كتابة الـ Compute Method:

- تُستدعى على Recordset قد يحتوي عدة Records، فتُكتب بـ Loop كما شرح الفصل 13.
- **يجب أن تعيّن قيمة لكل Record في كل الحالات**، بما فيها الحالات التي لا تتوفر فيها البيانات، كما في الفرع `else` أعلاه. فإذا لم تُعيَّن قيمة لـ Record، يرفع Odoo خطأً عند قراءته.
- يبدأ اسمها بـ `_compute_` وفق العرف المتبع، ويُتبع باسم الـ Field.

---

## Dependencies

يحدد الـ Decorator المسمى `@api.depends` الـ Fields التي تعتمد عليها القيمة. ويستخدمها الـ ORM لمعرفة متى يعيد الحساب: كلما تغير Field منها، يُعلَّم الـ Computed Field على أنه يحتاج إعادة حساب في الـ Records المتأثرة.

وتقبل الـ Dependencies Paths عبر العلاقات:

```python
# hospital.appointment
@api.depends("patient_id.birth_date")
def _compute_patient_age(self):
    ...

# hospital.doctor
@api.depends("appointment_ids.state")
def _compute_done_count(self):
    ...
```

> [!IMPORTANT]
> الـ Dependency الناقصة لا تسبب خطأً ظاهرًا، بل تسبب قيمًا قديمة. فإذا اعتمد الحساب على `duration` ولم تُذكر في `@api.depends`، يبقى الـ Stored Field على قيمته القديمة عند تعديل المدة. لذلك تُراجع الـ Dependencies بعد كل تعديل في الـ Compute Method: كل Field تقرؤه الـ Method يجب أن يظهر فيها.

وإذا اعتمدت القيمة على شيء في الـ Context، كاللغة أو الشركة الحالية، يُستخدم `@api.depends_context`:

```python
@api.depends_context("company")
def _compute_company_specific_value(self):
    ...
```

---

## ‏Stored وNon-stored

الـ Computed Field **غير مخزن** افتراضيًا: لا Column له في الـ Database، ويُحسب عند كل قراءة. وتجعله `store=True` مخزنًا: يُحسب عند تغير الـ Dependencies، وتُحفظ قيمته في Column.

| | Non-stored | Stored |
|---|---|---|
| وقت الحساب | عند كل قراءة | عند تغير الـ Dependencies |
| البحث والترتيب والتجميع | غير ممكن افتراضيًا | ممكن، كأي Field |
| الظهور في الـ Domains | لا، إلا بـ Search Method | نعم |
| تكلفة القراءة | الحساب في كل مرة | قراءة Column |
| تكلفة الكتابة | لا شيء | إعادة الحساب عند تغير الـ Dependencies |

وتحدد طبيعة القيمة القرار في كثير من الحالات. فعمر المريض يتغير بمرور الزمن دون أن يتغير أي Field، فلا يصح تخزينه، لأن القيمة المخزنة لن يُعاد حسابها في يوم الميلاد. أما وقت انتهاء الموعد فلا يتغير إلا بتغير البداية أو المدة، ويُحتاج إليه في البحث عن التعارضات، فيُخزَّن.

```python
from datetime import timedelta

end = fields.Datetime(compute="_compute_end", store=True, index=True)

@api.depends("start", "duration")
def _compute_end(self):
    for appointment in self:
        if appointment.start:
            appointment.end = appointment.start + timedelta(hours=appointment.duration)
        else:
            appointment.end = False
```

---

## ‏Inverse وSearch

### Inverse

الـ Computed Field للقراءة فقط افتراضيًا. وتجعل الـ Attribute `inverse` تعديله ممكنًا، بـ Method تكتب القيمة الجديدة في الـ Fields التي اشتُق منها:

```python
end = fields.Datetime(compute="_compute_end", inverse="_inverse_end", store=True)

def _inverse_end(self):
    for appointment in self:
        if appointment.start and appointment.end:
            delta = appointment.end - appointment.start
            appointment.duration = delta.total_seconds() / 3600
```

بهذا يستطيع المستخدم تعديل وقت الانتهاء، فيُعاد حساب المدة. وهذا المثال للتوضيح فقط، ولا يُضاف إلى Model الموعد في هذا المقرر، فيبقى `end` فيه للقراءة فقط وتُعدَّل المدة نفسها.

### Search

لا يمكن البحث في Computed Field غير مخزن، لأنه لا Column له. وتتيح الـ Attribute `search` ذلك بـ Method تحوّل شرط البحث على الـ Field إلى Domain على Stored Fields:

```python
age = fields.Integer(compute="_compute_age", search="_search_age")

def _search_age(self, operator, value):
    if operator == "<=":
        operator, value = "<", value + 1
    elif operator == ">":
        operator, value = ">=", value + 1
    if operator not in ("<", ">="):
        return NotImplemented
    boundary = fields.Date.context_today(self) - relativedelta(years=value)
    return [("birth_date", ">" if operator == "<" else "<=", boundary)]
```

تستقبل الـ Search Method الـ Operator والقيمة، وتُرجع Domain مكافئًا على Stored Fields. ويعمل هذا المثال على مرحلتين:

1. يوحّد الـ Operators. فالعمر عدد صحيح، والشرط «العمر ≤ 64» يساوي «العمر < 65»، والشرط «العمر > 64» يساوي «العمر ≥ 65». فيبقى شكلان فقط: `<` و`>=`.
2. يحوّل الشرط إلى تاريخ ميلاد. فمن عمره أقل من N وُلد بعد تاريخ اليوم مطروحًا منه N سنة، ومن عمره N أو أكثر وُلد في ذلك التاريخ أو قبله.

وإذا لم تدعم الـ Method الـ Operator، كـ `=`، تُرجع `NotImplemented`. فيحاول الـ ORM صياغة الشرط بـ Operator مكافئ تدعمه، فإن لم يجد رفض البحث برسالة خطأ. وبهذا يصبح الشرط `("age", ">=", 65)` ممكنًا في البحث والـ Filters.

---

## Editable Computed Fields

قد تكون القيمة مقترحة بحساب، لكن يحق للمستخدم تغييرها. مثلًا: مدة الموعد الافتراضية تختلف بحسب الطبيب، وعند اختيار الطبيب تُقترح مدته المعتادة، ويستطيع موظف الاستقبال تعديلها.

```python
# In hospital.doctor
appointment_duration = fields.Float(string="Default Duration (hours)", default=0.5)

# In hospital.appointment
duration = fields.Float(
    string="Duration (hours)",
    compute="_compute_duration", store=True, readonly=False, precompute=True,
)

@api.depends("doctor_id")
def _compute_duration(self):
    for appointment in self:
        appointment.duration = appointment.doctor_id.appointment_duration or 0.5
```

| الـ Attribute | الأثر |
|---|---|
| `store=True` | تُحفظ القيمة، بما فيها تعديل المستخدم |
| `readonly=False` | يستطيع المستخدم تعديلها |
| `precompute=True` | تُحسب القيمة قبل إدراج الـ Record في الـ Database لا بعده، فيُكتب الـ Record بأمر واحد بدل إدراج ثم تحديث. وتلزم إذا كان على الـ Field نفسه Constraint في الـ Database، كـ `CHECK(duration > 0)` في الفصل 17 |

يُعاد حساب القيمة عند تغير الطبيب، فيُستبدل أي تعديل يدوي سابق. وهذا السلوك مقصود: تغيير الطبيب يعني أن المدة المقترحة تغيرت.

وهذا النمط هو ما يوصي به Odoo لاقتراح القيم المشتقة من Fields أخرى، بدل الـ Onchange الذي يعرضه القسم التالي، لأنه يعمل في كل Paths الإنشاء، لا في الـ Form وحدها.

---

## Related Fields

الـ **Related Field** حالة خاصة من الـ Computed Field، تعرض قيمة Field في Record مرتبط:

```python
phone = fields.Char(related="partner_id.phone", readonly=False)
email = fields.Char(related="partner_id.email", readonly=False)
```

يقرأ الـ Field القيمة من الـ Contact المرتبط بالمريض. وهو غير مخزن افتراضيًا، فالقيمة محفوظة في الـ Contact وحده، ولا تتناقض نسختان منها. وتجعله `readonly=False` قابلًا للتعديل، فيكتب التعديل في الـ Contact نفسه.

> [!WARNING]
> تعديل Related Field يكتب في الـ Record المرتبط. فإذا لم يكن للمريض Contact، يضيع التعديل دون رسالة خطأ، لأنه لا يوجد Record يُكتب فيه. ولذلك سيُنشئ الفصل 18 Contact تلقائيًا لكل مريض جديد.

ويُخزَّن الـ Related Field بـ `store=True` عندما يُحتاج إلى البحث فيه أو التجميع بحسبه بكفاءة، مع قبول تكلفة تحديثه عند تغير المصدر.

---

## Onchange

الـ **Onchange** Method تُنفَّذ في الـ Form عندما يغيّر المستخدم Field معينًا، قبل حفظ الـ Record. وتعمل على Record مؤقت، أي Record في الذاكرة يحمل قيم الـ Form الحالية ولم يُحفظ بعد، فقد لا يكون له `id` في الـ Database، وما تعيّنه من قيم يُعاد إلى الواجهة:

```python
@api.onchange("patient_id", "start")
def _onchange_patient_same_day(self):
    if not (self.patient_id and self.start):
        return
    day_start = self.start.replace(hour=0, minute=0, second=0)
    same_day = self.env["hospital.appointment"].search_count([
        ("patient_id", "=", self.patient_id.id),
        ("id", "!=", self._origin.id),
        ("state", "in", ["draft", "confirmed"]),
        ("start", ">=", day_start),
        ("start", "<", day_start + timedelta(days=1)),
    ])
    if same_day:
        return {
            "warning": {
                "title": self.env._("Existing appointment"),
                "message": self.env._("This patient already has an open appointment on the same day."),
                "type": "notification",
            },
        }
```

يُرجع الـ Onchange Dictionary فيه الـ Key `warning`، فتعرضه الواجهة للمستخدم. والقيمة `"type": "notification"` تعرضه إشعارًا جانبيًا يختفي وحده بدل نافذة تتطلب الإغلاق. وتُحسب حدود اليوم في هذا المثال بتوقيت UTC تبسيطًا، وهو كافٍ لتنبيه لا يمنع الحفظ. أما القواعد الملزمة فتُبنى بحسب توقيت المستخدم، كما شرح الفصل 15.

Attributes الـ Onchange:

- **يعمل في الـ Form فقط.** لا يُنفَّذ عند الإنشاء من الكود أو من الـ API أو من الـ Import.
- **يعمل على Record مؤقت.** لا يُستدعى فيه `create` أو `write` أو `unlink`، ويُعيَّن فيه ما يلزم من Fields مباشرة. ويُستخدم `self._origin` للوصول إلى الـ Record الأصلي عند تعديل Record موجود.
- **يستطيع إظهار تحذير** بإرجاع `dict` يحتوي الـ Key `warning`، دون أن يمنع الحفظ.

ولأنه لا يعمل خارج الـ Form، فلا يُعتمد عليه في فرض قاعدة يجب أن تُطبَّق دائمًا. فالتحذير أعلاه مناسب للـ Onchange لأنه تنبيه للمستخدم، أما منع التعارض الفعلي فConstraint يعرضه الفصل التالي.

---

## اختيار الأداة المناسبة

| الحالة | الأداة |
|---|---|
| قيمة تُشتق دائمًا من Fields أخرى | Computed Field |
| قيمة مشتقة يُحتاج إلى البحث فيها أو التجميع بحسبها | ‏Stored Computed Field |
| قيمة مشتقة تتغير مع الزمن دون تغير البيانات | ‏Computed Field غير مخزن، مع Search Method إذا لزم البحث |
| عرض قيمة من Record مرتبط | Related Field |
| قيمة مقترحة يستطيع المستخدم تغييرها | ‏Stored Computed Field مع `readonly=False` |
| تنبيه المستخدم أثناء إدخال البيانات | Onchange |
| قاعدة يجب ألا تُخالف | ‏Constraint (الفصل 17) |

---

## تطبيق على المستشفى

### المريض

**‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافات)

```python
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    # ... fields from previous chapters ...

    age = fields.Integer(compute="_compute_age", search="_search_age")
    phone = fields.Char(related="partner_id.phone", readonly=False)
    email = fields.Char(related="partner_id.email", readonly=False)
    appointment_count = fields.Integer(compute="_compute_appointment_count")

    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for patient in self:
            patient.age = relativedelta(today, patient.birth_date).years if patient.birth_date else 0

    def _search_age(self, operator, value):
        if operator == "<=":
            operator, value = "<", value + 1
        elif operator == ">":
            operator, value = ">=", value + 1
        if operator not in ("<", ">="):
            return NotImplemented
        boundary = fields.Date.context_today(self) - relativedelta(years=value)
        return [("birth_date", ">" if operator == "<" else "<=", boundary)]

    @api.depends("appointment_ids")
    def _compute_appointment_count(self):
        counts = dict(self.env["hospital.appointment"]._read_group(
            [("patient_id", "in", self.ids)], ["patient_id"], ["__count"],
        ))
        for patient in self:
            patient.appointment_count = counts.get(patient, 0)
```

تحسب `relativedelta`، من Library `dateutil` المثبتة مع Odoo، الفرق بين تاريخين بالسنوات والأشهر والأيام، فتُرجع `.years` عدد السنوات الكاملة. وتُرجع `_read_group` List فيها Tuple لكل مجموعة: Record المريض ثم عدد مواعيده، فيحوّلها `dict` إلى Dictionary من المريض إلى العدد.

يُحسب `appointment_count` لكل المرضى في Query واحد، تطبيقًا لما عرضه الفصل 13 عن تجنب الـ N+1 Queries. وسيُستخدم في الفصل 18 لعرض عدد المواعيد على زر في شاشة المريض.

### الطبيب والموعد

**‏`custom-addons/hospital/models/hospital_doctor.py`** (الإضافة)

```python
    appointment_duration = fields.Float(string="Default Duration (hours)", default=0.5)
```

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافات والتعديلات)

```python
from datetime import timedelta

from odoo import api, fields, models


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ...

    duration = fields.Float(
        string="Duration (hours)",
        compute="_compute_duration", store=True, readonly=False, precompute=True,
    )
    end = fields.Datetime(compute="_compute_end", store=True, index=True)
    patient_age = fields.Integer(related="patient_id.age")

    @api.depends("doctor_id")
    def _compute_duration(self):
        for appointment in self:
            appointment.duration = appointment.doctor_id.appointment_duration or 0.5

    @api.depends("start", "duration")
    def _compute_end(self):
        for appointment in self:
            if appointment.start:
                appointment.end = appointment.start + timedelta(hours=appointment.duration)
            else:
                appointment.end = False
```

يحل `duration` المحسوب محل التعريف السابق الذي كانت قيمته الافتراضية ثابتة `0.5`. ويُضاف إلى الـ Model الـ Onchange الخاص بتنبيه المريض الذي عرضه قسم Onchange.

### الواجهة

تُضاف الـ Fields الجديدة إلى الـ Views التي بناها الفصل 11.

**‏`custom-addons/hospital/views/hospital_patient_views.xml`**: في الـ List، بعد `gender`:

```xml
<field name="age"/>
<field name="phone" optional="show"/>
```

وفي الـ Form، داخل الـ Group `identity`، بعد `birth_date` و`partner_id`:

```xml
<field name="age"/>
...
<field name="phone" widget="phone"/>
<field name="email" widget="email"/>
```

وفي الـ Search View، داخل `<search>`:

```xml
<filter name="filter_senior" string="65 and Over" domain="[('age', '>=', 65)]"/>
```

**‏`custom-addons/hospital/views/hospital_doctor_views.xml`**: في الـ Form، بعد `user_id`، لتحديد المدة الافتراضية لمواعيد الطبيب:

```xml
<field name="appointment_duration" widget="float_time"/>
```

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`**: في الـ Form، `patient_age` بعد `patient_id`، و`end` بعد `duration`:

```xml
<field name="patient_age"/>
...
<field name="end"/>
```

ثم يُحدَّث الـ Module:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -u hospital --stop-after-init
```

يُنشئ التحديث Column `end` في الـ Table، ويحسب قيمته لكل المواعيد الموجودة، لأنه Stored Field. أما `age` و`phone` و`email` فلا Columns لها في Table المرضى. و`phone` و`email` Fields جديدة لم تكن في Model المريض من قبل، فبياناتهما محفوظة في الـ Contact المرتبط عبر `partner_id` منذ الفصل 12.

يعمل هذا الـ Filter مع أن `age` غير مخزن، بفضل الـ Search Method.

---

## Summary

- الـ Computed Field يُحسب بـ Method تعيّن قيمة لكل Record في كل الحالات.
- ‏`@api.depends` يحدد متى يُعاد الحساب، والـ Dependency الناقصة تسبب قيمًا قديمة دون خطأ.
- الـ Computed Field غير مخزن افتراضيًا، و`store=True` يتيح البحث والتجميع مقابل تكلفة إعادة الحساب.
- القيم التي تتغير مع الزمن لا تُخزَّن، ويُضاف إليها Search Method عند الحاجة.
- ‏`inverse` يجعل الـ Computed Field قابلًا للتعديل، و`readonly=False` مع `store=True` يجعل القيمة المحسوبة اقتراحًا قابلًا للتغيير.
- الـ Related Field يعرض قيمة من Record مرتبط دون نسخها، وتعديله يكتب في المصدر.
- الـ Onchange يعمل في الـ Form فقط، ويناسب التنبيهات، ولا يُعتمد عليه في فرض القواعد.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Computed Field | ‏Field تُحسب قيمته بـ Method |
| Compute Method | الـ Method التي تحسب قيمة الـ Computed Field |
| Dependency | ‏Field تعتمد عليه القيمة المحسوبة، ويُعلن في `@api.depends` |
| Stored Computed Field | ‏Computed Field تُحفظ قيمته في Column |
| Inverse Method | ‏Method تكتب تعديل الـ Computed Field في مصادره |
| Search Method | ‏Method تحول شرطًا على Computed Field غير مخزن إلى Domain |
| Precompute | حساب القيمة قبل إدراج الـ Record في الـ Database |
| Related Field | ‏Field يعرض قيمة من Record مرتبط |
| Onchange | ‏Method تُنفذ في الـ Form عند تغيير Field قبل الحفظ |
| `_origin` | الـ Record الأصلي في الـ Database عند العمل على Record مؤقت في الـ Onchange |

---

## Review Questions

**1.** ما المشكلة في الـ Compute Method التالية؟

```python
@api.depends("birth_date")
def _compute_age(self):
    today = fields.Date.context_today(self)
    for patient in self:
        if patient.birth_date:
            patient.age = relativedelta(today, patient.birth_date).years
```

> [!success]- الإجابة
> لا تعيّن قيمة للمرضى الذين لا يملكون تاريخ ميلاد. والـ Compute Method يجب أن تعيّن قيمة لكل Record، فيرفع Odoo خطأً عند قراءة `age` لهؤلاء المرضى. يُضاف فرع يعيّن `0`.

**2.** أُضيف إلى حساب `end` الـ Field المسمى `doctor_id.buffer_minutes` لإضافة فاصل بعد كل موعد، دون تعديل `@api.depends`. ما الأثر؟

> [!success]- الإجابة
> لا يظهر خطأ، لكن تعديل `buffer_minutes` في الطبيب لا يعيد حساب `end` في مواعيده، فتبقى القيم المخزنة قديمة. يجب إضافة `"doctor_id.buffer_minutes"` إلى `@api.depends`.

**3.** لماذا لا يُخزَّن `age` في المريض، مع أن البحث فيه مطلوب؟ وكيف أمكن البحث فيه؟

> [!success]- الإجابة
> لأن العمر يتغير بمرور الزمن دون أن يتغير `birth_date`، فلا يُعاد حساب القيمة المخزنة في يوم الميلاد، وتصبح خاطئة. وأمكن البحث فيه بإضافة Search Method تحول الشرط على العمر إلى شرط على `birth_date`.

**4.** يريد مطور اقتراح طبيب الموعد تلقائيًا بحسب التخصص الذي يختاره موظف الاستقبال. هل يستخدم Onchange أم Computed Field؟ علّل.

> [!success]- الإجابة
> ‏Stored Computed Field بـ `readonly=False`، يعتمد على التخصص. فهو يعمل في كل Paths الإنشاء، بما فيها الكود والـ API والـ Import، بينما يعمل الـ Onchange في الـ Form وحدها.

**5.** عدّل موظف الاستقبال هاتف مريض من شاشته، ثم فتح الـ Contact المرتبط به. ما القيمة التي يجدها؟ ولماذا؟

> [!success]- الإجابة
> يجد الرقم الجديد. الـ Field المسمى `phone` في المريض Related Field بـ `readonly=False`، فتعديله يكتب في `partner_id.phone` مباشرة، والقيمة محفوظة في الـ Contact وحده.

**6.** لماذا لا يُستدعى `self.write(...)` داخل الـ Onchange؟

> [!success]- الإجابة
> لأن الـ Onchange يعمل على Record مؤقت يمثل قيم الـ Form قبل الحفظ، وقد لا يكون الـ Record موجودًا في الـ Database أصلًا. تُعيَّن القيم مباشرة على `self`، فتعود إلى الواجهة، ويحفظها المستخدم مع الـ Record.

---

## Sources

- [Odoo 20 — ORM API: Computed Fields](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Server Framework 101: Computed Fields and Onchanges](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/08_compute_onchange.html)
- [Odoo 20 — `odoo/orm/fields.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/fields.py)
- [Odoo 20 — `odoo/orm/decorators.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/decorators.py)

---

**Previous:** [15 Environment and Context](15%20Environment%20and%20Context.md) · [Syllabus](../SYLLABUS.md) · **Next:** [17 Constraints](17%20Constraints.md)
