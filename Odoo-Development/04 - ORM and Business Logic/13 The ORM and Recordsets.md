---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 13 The ORM and Recordsets

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Recordset|Recordset]]
- [[#الوصول إلى الـ Fields|الوصول إلى الـ Fields]]
- [[#عمليات الـ Recordsets|عمليات الـ Recordsets]]
- [[#CRUD|CRUD]]
- [[#Search|Search]]
- [[#Aggregation|Aggregation]]
- ‏[[#‏Methods في الـ Model|Methods في الـ Model]]
- ‏[[#‏Prefetching والأداء|Prefetching والأداء]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

بنى الباب السابق الـ Data Model وواجهاته. وينتقل هذا الباب إلى منطق العمل، أي الكود الذي يقرأ البيانات ويعدّلها ويفرض قواعدها. وكل هذا الكود يمر عبر الـ ORM.

يعرض هذا الفصل المفهوم الذي يقوم عليه التعامل مع البيانات في Odoo: الـ **Recordset**. ثم يعرض العمليات الأساسية على البيانات، من الإنشاء والبحث إلى التعديل والحذف والتجميع، والأسلوب الصحيح لكتابة Methods تعمل على عدة Records بكفاءة.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يشرح مفهوم الـ Recordset، ويتنبأ بسلوك الوصول إلى Field على Recordset من Record واحد أو أكثر.
2. يستخدم عمليات الـ Recordsets: التكرار والتصفية والترتيب والتجميع والعمليات على المجموعات.
3. ينفذ عمليات CRUD والبحث والتجميع بالـ ORM.
4. يكتب Methods في الـ Model تعمل على أي عدد من الـ Records.
5. يتجنب أنماط الكود التي تُضعف الأداء، مثل البحث داخل الـ Loops.

---

## Recordset

في Odoo، لا يتعامل الكود مع Record منفرد كما في معظم أطر الـ ORM الأخرى، بل مع **Recordset**: مجموعة مرتبة من الـ Records من Model واحد، قد تحتوي Record واحدًا، أو عدة Records، أو لا شيء.

```python
>>> patients = env["hospital.patient"].search([])
>>> patients
hospital.patient(3, 1, 2)
>>> len(patients)
3
>>> patients.ids
[3, 1, 2]
>>> empty = env["hospital.patient"]
>>> empty
hospital.patient()
>>> bool(empty)
False
```

يعرض الـ Recordset اسم الـ Model وIDs الـ Records فيه. والـ Expression `env["hospital.patient"]` نفسه Recordset فارغ من هذا الـ Model، ويُستخدم نقطة انطلاق لاستدعاء Methods لا تتعلق بـ Record معين، كالبحث والإنشاء.

ويُحصل على Recordset من IDs معروفة بـ `browse`:

```python
>>> env["hospital.patient"].browse([1, 2])
hospital.patient(1, 2)
```

لا يتحقق `browse` من وجود الـ Records في الـ Database. فإذا كان الـ ID غير موجود، يظهر الخطأ عند أول محاولة لقراءة Field. ويُستخدم `exists()` لاستبعاد الـ Records غير الموجودة.

---

## الوصول إلى الـ Fields

### Singleton

الوصول إلى Field بالصيغة `record.field_name` مسموح فقط على Recordset يحتوي Record واحدًا، ويسمى **Singleton**:

```python
>>> patient = env["hospital.patient"].browse(1)
>>> patient.name
'Fahad Ahmed'
>>> patients.name
ValueError: Expected singleton: hospital.patient(3, 1, 2)
```

ولذلك تُكتب معالجة عدة Records بـ Loop، وكل Element في التكرار Recordset من Record واحد:

```python
for patient in patients:
    print(patient.name)
```

وتتحقق الـ Method المسماة `ensure_one()` من أن الـ Recordset Singleton، وترفع الخطأ نفسه إذا لم يكن كذلك. وتُستخدم في بداية الـ Methods التي لا معنى لها إلا لـ Record واحد، كالزر الذي يفتح شاشة Record.

### قيم الـ Fields في Python

| نوع الـ Field | القيمة في Python | القيمة عند عدم التعيين |
|---|---|---|
| ‏`Char` و`Text` و`Html` و`Selection` | `str` | `False` |
| `Integer` | `int` | `0` |
| ‏`Float` و`Monetary` | `float` | `0.0` |
| `Boolean` | `bool` | `False` |
| `Date` | `datetime.date` | `False` |
| `Datetime` | `datetime.datetime` | `False` |
| `Many2one` | ‏Recordset من Record واحد | ‏Recordset فارغ |
| ‏`One2many` و`Many2many` | Recordset | ‏Recordset فارغ |

استخدام `False` للقيم الفارغة في الأنواع النصية والتواريخ سمة موروثة في Odoo، ويجب مراعاتها في الشروط. فالتحقق الصحيح من وجود قيمة هو `if patient.birth_date:`، لا `if patient.birth_date is not None:`.

### التنقل عبر العلاقات

قيمة الـ Many2one Recordset، فيمكن متابعة التنقل منه مباشرة:

```python
>>> appointment.patient_id.partner_id.phone
'+966500000000'
```

وإذا كانت أي حلقة في السلسلة فارغة، تُرجع السلسلة قيمة فارغة بدل الخطأ. فإذا لم يكن للمريض Contact، تُرجع العبارة السابقة `False`.

---

## عمليات الـ Recordsets

### `mapped`

تُرجع قيم Field من كل الـ Records. وإذا كان الـ Field علاقيًا، تُرجع Recordset موحدًا دون تكرار:

```python
>>> appointments.mapped("start")
[datetime(2026, 12, 1, 9, 0), datetime(2026, 12, 1, 10, 0)]
>>> appointments.mapped("patient_id")
hospital.patient(1, 3)
>>> appointments.mapped("doctor_id.specialty_ids.name")
['Cardiology', 'Pediatrics']
```

### `filtered`

تُرجع الـ Records التي تحقق شرطًا، ويُكتب الشرط Function (مثل `lambda`) تستقبل Record واحدًا، أو اسم Field تُقبل الـ Records التي تكون قيمته فيها غير فارغة:

```python
>>> appointments.filtered(lambda a: a.state == "confirmed")
>>> patients.filtered("birth_date")          # Patients with a birth date
```

وتقبل `filtered_domain` شرطًا بصيغة الـ Domain التي يعرضها الفصل 14.

### ‏`sorted` و`grouped`

```python
>>> appointments.sorted("start")                      # By field
>>> appointments.sorted(lambda a: a.duration, reverse=True)
>>> appointments.grouped("doctor_id")
{hospital.doctor(1,): hospital.appointment(4, 7), hospital.doctor(2,): hospital.appointment(5,)}
```

### العمليات على المجموعات

| الـ Expression | النتيجة |
|---|---|
| `a \| b` | الاتحاد دون تكرار |
| `a & b` | التقاطع |
| `a - b` | Records `a` غير الموجودة في `b` |
| `record in records` | هل الـ Record ضمن المجموعة |

> [!NOTE]
> تعمل كل هذه العمليات في الذاكرة على Recordset محمَّل. فإذا كان الهدف تصفية Records من الـ Database، فالبحث بـ Domain أكفأ من تحميل كل الـ Records ثم تصفيتها بـ `filtered`.

---

## CRUD

### `create`

تستقبل `create` List من الـ `dict`، وتُرجع Recordset بالـ Records المنشأة. وتقبل `dict` واحدًا أيضًا للتوافق:

```python
patients = env["hospital.patient"].create([
    {"name": "Omar Khalid", "gender": "male"},
    {"name": "Yousef Saad", "gender": "male"},
])
```

إنشاء عدة Records في استدعاء واحد أكفأ من استدعاء `create` في Loop، لأن الـ ORM يجمع العمليات في Queries أقل.

### `write`

تُطبَّق `write` على Recordset، وتعيّن القيم نفسها لكل الـ Records فيه:

```python
appointments.write({"state": "cancelled"})
```

ويمكن أيضًا التعيين المباشر على Singleton، وهو يستدعي `write` داخليًا:

```python
appointment.state = "confirmed"
```

### ‏`unlink` و`copy`

```python
appointment.unlink()                                   # Delete
new_patient = patient.copy({"name": "Copy of Fahad"})   # Duplicate with overrides
```

تحذف `unlink` Records الـ Recordset، وتخضع لسياسات `ondelete` التي عرضها الفصل 12. وتُنشئ `copy` نسخة من الـ Record، متجاهلة الـ Fields التي تحمل `copy=False`.

وكل هذه العمليات تخضع للـ Permissions. فإذا استُدعيت `unlink` بحساب موظف استقبال على مريض، يُرفع `AccessError`.

---

## Search

```python
patients = env["hospital.patient"].search(
    [("gender", "=", "female")],
    order="name",
    limit=10,
    offset=0,
)
count = env["hospital.patient"].search_count([("gender", "=", "female")])
```

| الـ Parameter | الوظيفة |
|---|---|
| `domain` | شرط البحث (الفصل 14)، والـ List الفارغة تعني كل الـ Records |
| `order` | الترتيب، ويحل محل `_order` الافتراضي |
| ‏`limit` و`offset` | عدد النتائج والإزاحة، للتقسيم إلى صفحات |

ويستبعد البحث افتراضيًا الـ Records المؤرشفة في الـ Models التي تحتوي الـ Field المسمى `active`. ويعرض الفصل 15 طريقة تضمينها.

### `search_fetch`

تجمع `search_fetch` بين البحث وتحميل Fields محددة في Query واحد:

```python
appointments = env["hospital.appointment"].search_fetch(
    [("state", "=", "confirmed")],
    ["start", "patient_id", "doctor_id"],
)
```

وهي مفيدة عندما يُعرف مسبقًا أن الكود سيقرأ هذه الـ Fields من كل النتائج.

### ‏`read` و`search_read`

تُرجع هاتان الـ Methods Lists من الـ `dict` بدل Recordsets، وتُستخدمان أساسًا في الاستدعاءات الخارجية عبر الـ API، حيث لا يمكن نقل Recordset. أما داخل كود Python فالـ Recordset هو الأسلوب المعتمد.

---

## Aggregation

لحساب إحصاءات مجمعة يُستخدم `_read_group`، فيُنفَّذ التجميع في PostgreSQL بدل تحميل الـ Records:

```python
>>> env["hospital.appointment"]._read_group(
...     domain=[("state", "=", "done")],
...     groupby=["doctor_id"],
...     aggregates=["__count", "duration:sum"],
... )
[(hospital.doctor(1,), 12, 6.5), (hospital.doctor(2,), 8, 4.0)]
```

| الـ Parameter | الصيغة |
|---|---|
| `groupby` | أسماء Fields، أو `field:granularity` للتواريخ مثل `start:month` |
| `aggregates` | ‏`field:function` مثل `duration:sum`، و`__count` لعدد الـ Records |

تُرجع النتيجة List من الـ Tuples، كل Tuple لمجموعة: قيم الـ Fields المذكورة في `groupby` أولًا، ثم قيم الـ Aggregates بترتيب `aggregates`. وقيم الـ Many2one فيها Recordsets.

> [!NOTE]
> تغيرت هذه الواجهة بين الإصدارات. فقبل Odoo 17 كانت `read_group` تُرجع Lists من الـ `dict` بصيغة مختلفة. وفي Odoo 20 أصبحت `read_group` العامة تقبل الـ Parameters نفسها التي تقبلها `_read_group` وتُرجع Tuples، مع استبدال الـ Recordsets بـ IDs لتناسب الاستدعاءات الخارجية. يستخدم كود Python الداخلي `_read_group`.

---

## ‏Methods في الـ Model

### نمط الـ Loop

الـ Method المعرّفة في الـ Model تُستدعى على Recordset، و`self` فيها هو هذا الـ Recordset. ولأنه قد يحتوي أي عدد من الـ Records، تُكتب معظم الـ Methods بـ Loop:

```python
def action_cancel(self):
    for appointment in self:
        appointment.state = "cancelled"
```

وحين تكون القيمة واحدة لكل الـ Records، يكفي `write` على الـ Recordset كله دون Loop:

```python
def action_cancel(self):
    self.write({"state": "cancelled"})
```

### `@api.model`

الـ Method التي لا تتعلق بـ Records معينة، كالبحث أو الإنشاء أو إحصاءات عامة، تُعلَّم بالـ Decorator المسمى `@api.model`. ويكون `self` فيها Recordset فارغًا يُستخدم للوصول إلى الـ Model:

```python
from odoo import api, fields

@api.model
def get_today_count(self):
    today = fields.Date.context_today(self)
    return self.search_count([("start", ">=", today)])
```

### Private Methods

الـ Methods التي يبدأ اسمها بشرطة سفلية `_` لا يمكن استدعاؤها من خارج الـ Server عبر الـ API. وتُستخدم هذه القاعدة لفصل الـ Methods الداخلية عن تلك التي تستدعيها الواجهة، كالأزرار. ويضيف Odoo 20 الـ Decorator المسمى `@api.private` لمنع الاستدعاء الخارجي لـ Method لا يبدأ اسمها بشرطة سفلية.

---

## ‏Prefetching والأداء

عند قراءة Field من Record في Recordset، لا يقرأ الـ ORM هذا الـ Field للـ Record وحده، بل يقرؤه لكل Records الـ Recordset الذي جاء منه الـ Record في Query واحد، ويحفظ النتائج في الـ Cache. ويسمى هذا السلوك **Prefetching**. ولذلك فإن الـ Loop التالية تُنفّذ عددًا ثابتًا من الـ Queries مهما كان عدد المواعيد:

```python
for appointment in appointments:
    print(appointment.patient_id.name)
```

لكن هذا الضمان يسقط إذا نُفذ بحث داخل الـ Loop، فيصبح عدد الـ Queries مساويًا لعدد التكرارات، وهي مشكلة تُعرف بـ **N+1 Queries**:

```python
# N+1: one search per patient
for patient in patients:
    count = env["hospital.appointment"].search_count([("patient_id", "=", patient.id)])
```

والحل جمع البيانات في Query واحد خارج الـ Loop:

```python
# One aggregated query
counts = dict(env["hospital.appointment"]._read_group(
    [("patient_id", "in", patients.ids)], ["patient_id"], ["__count"],
))
for patient in patients:
    count = counts.get(patient, 0)
```

وسيعود الفصل 31 إلى قياس الأداء وتحسينه بأدوات الـ Profiling.

---

## تطبيق على المستشفى

تُضاف إلى الطبيب والمريض Methods يستخدمها الكود والواجهة لاحقًا. وتُكتب كل Method داخل الـ Class الموجود في الملف، بعد تعريفات الـ Fields.

**‏`custom-addons/hospital/models/hospital_doctor.py`** (الإضافة)

```python
from datetime import datetime, time, timedelta

from odoo import api, fields, models


class HospitalDoctor(models.Model):
    # ... fields from chapter 12 ...

    def _get_appointments_for_day(self, day):
        """Return the active appointments of these doctors on the given date."""
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        return self.env["hospital.appointment"].search([
            ("doctor_id", "in", self.ids),
            ("start", ">=", start),
            ("start", "<", end),
            ("state", "!=", "cancelled"),
        ], order="start")
```

**‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافة)

```python
class HospitalPatient(models.Model):
    # ... fields from chapter 12 ...

    def _get_visit_counts(self):
        """Return {patient: number of done appointments} in one query."""
        groups = self.env["hospital.appointment"]._read_group(
            [("patient_id", "in", self.ids), ("state", "=", "done")],
            ["patient_id"],
            ["__count"],
        )
        return dict(groups)
```

ويُختبران من الـ Odoo Shell:

```python
>>> from datetime import date
>>> doctors = env["hospital.doctor"].search([])
>>> doctors._get_appointments_for_day(date(2026, 12, 1))
hospital.appointment(4, 7, 5)
>>> env["hospital.patient"].search([])._get_visit_counts()
{hospital.patient(1,): 3, hospital.patient(3,): 1}
```

تعمل الـ Methods الاثنتان على أي عدد من الـ Records، فتستطيع الواجهة استدعاءهما لطبيب واحد أو لكل الأطباء، دون أن يتغير عدد الـ Queries. ويحدد الـ Datetime في الـ Method الأولى بداية اليوم ونهايته بتوقيت UTC، وهو تبسيط مقصود في هذا الفصل؛ وسيعالج الفصل 15 الـ Timezone للمستخدم.

---

## Summary

- كل تعامل مع البيانات في Odoo يتم عبر Recordsets: مجموعات مرتبة من Records Model واحد.
- قراءة Field بالصيغة `record.field` تحتاج Singleton، وتُعالج عدة Records بـ Loop.
- القيم الفارغة في معظم الأنواع `False`، والـ Relational Fields تُرجع Recordsets.
- ‏`mapped` و`filtered` و`sorted` و`grouped` والعمليات على المجموعات تعمل في الذاكرة.
- ‏`create` تقبل List قيم، و`write` و`unlink` تُطبَّقان على Recordset، وكلها تخضع للـ Permissions.
- ‏`search` و`search_count` و`search_fetch` للبحث، و`_read_group` للتجميع داخل الـ Database.
- الـ Methods تُكتب لتعمل على أي عدد من الـ Records، و`@api.model` للـ Methods التي لا تتعلق بـ Records.
- الـ Prefetching يجعل قراءة الـ Fields في الـ Loops كفؤة، والبحث داخل الـ Loops يسبب N+1 Queries.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Recordset | مجموعة مرتبة من Records Model واحد |
| Singleton | ‏Recordset يحتوي Record واحدًا |
| `browse` | الحصول على Recordset من IDs معروفة |
| CRUD Methods | ‏`create` و`read` و`write` و`unlink` |
| `search` | البحث عن Records بـ Domain وإرجاعها Recordset |
| `_read_group` | تجميع الـ Records وحساب Aggregates داخل الـ Database |
| `@api.model` | ‏Decorator لـ Method لا تتعلق بـ Records معينة |
| Private Method | ‏Method يبدأ اسمها بـ `_` ولا يمكن استدعاؤها عبر الـ API |
| Prefetching | تحميل Field لكل Records الـ Recordset في Query واحد |
| Cache | ذاكرة الـ ORM التي تحفظ قيم الـ Fields المحملة |
| N+1 Queries | تنفيذ Query لكل Element في Loop بدل Query واحد للجميع |

---

## Review Questions

**1.** ما نتيجة كل Expression مما يلي، إذا كان `patients` يحتوي ثلاثة Records؟ (أ) `len(patients)`، (ب) `patients.name`، (ج) `patients[0].name`.

> [!success]- الإجابة
> - أ) `3`.
> - ب) `ValueError: Expected singleton`، لأن الـ Recordset يحتوي أكثر من Record.
> - ج) اسم المريض الأول، لأن الفهرسة تُرجع Singleton.

**2.** لماذا يُكتب الشرط `if patient.birth_date:` بدل `if patient.birth_date is not None:`؟

> [!success]- الإجابة
> لأن القيمة الفارغة للـ Date في Odoo هي `False` وليست `None`. فالشرط الثاني يكون صحيحًا دائمًا، حتى عندما لا يوجد تاريخ.

**3.** ما الفرق بين `appointments.mapped("patient_id")` و`[a.patient_id for a in appointments]`؟

> [!success]- الإجابة
> الأول يُرجع Recordset واحدًا من الـ Model المسمى `hospital.patient` دون تكرار، ويمكن تطبيق عمليات الـ Recordsets عليه مباشرة. والثاني Python List من Recordsets منفصلة، وتتكرر فيها الـ Records إذا تكرر المريض.

**4.** اكتب كودًا يلغي كل المواعيد المؤكدة لطبيب معين في Recordset اسمه `doctor`، بـ Query بحث واحد واستدعاء كتابة واحد.

> [!success]- الإجابة
> ```python
> env["hospital.appointment"].search([
>     ("doctor_id", "=", doctor.id),
>     ("state", "=", "confirmed"),
> ]).write({"state": "cancelled"})
> ```

**5.** ما المشكلة في الكود التالي، وكيف تُصلحها؟

```python
for doctor in doctors:
    doctor_appointments = env["hospital.appointment"].search([("doctor_id", "=", doctor.id)])
    print(doctor.name, len(doctor_appointments))
```

> [!success]- الإجابة
> يُنفذ بحثًا لكل طبيب، فيصبح عدد الـ Queries بعدد الأطباء (N+1). والحل تجميع العدد في Query واحد:
>
> ```python
> counts = dict(env["hospital.appointment"]._read_group(
>     [("doctor_id", "in", doctors.ids)], ["doctor_id"], ["__count"],
> ))
> for doctor in doctors:
>     print(doctor.name, counts.get(doctor, 0))
> ```

**6.** متى تُعلَّم Method بـ `@api.model`؟ ومتى تُكتب بـ Loop على `self`؟

> [!success]- الإجابة
> تُعلَّم بـ `@api.model` عندما لا تتعلق بـ Records معينة، كالبحث العام أو الإحصاءات. وتُكتب بـ Loop على `self` عندما تعمل على الـ Records التي استُدعيت عليها، كتغيير حالة مواعيد محددة.

---

## Sources

- [Odoo 20 — ORM API: Recordsets](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — ORM Changelog](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm/changelog.html)
- [Odoo 20 — Performance](https://www.odoo.com/documentation/20.0/developer/reference/backend/performance.html)
- [Odoo 20 — `odoo/orm/models.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/models.py)

---

**Previous:** [Project 3 - Hospital Core Models](../03%20-%20Module%20Structure%20and%20Data%20Model/Project%203%20-%20Hospital%20Core%20Models.md) · [Syllabus](../SYLLABUS.md) · **Next:** [14 Domains](14%20Domains.md)
