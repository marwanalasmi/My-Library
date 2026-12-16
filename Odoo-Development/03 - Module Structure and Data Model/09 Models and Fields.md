---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 3
kind: chapter
status: complete
---
# 09 Models and Fields

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Model|Model]]
- [[#Model Attributes|Model Attributes]]
- [[#Fields|Fields]]
- [[#Field Types|Field Types]]
- [[#Field Attributes|Field Attributes]]
- ‏[[#‏Automatic وReserved Fields|Automatic وReserved Fields]]
- [[#الـ Model المسمى hospital.patient|الـ Model المسمى hospital.patient]]
- [[#ما يحدث في الـ Database|ما يحدث في الـ Database]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

الـ **Model** هو المفهوم المركزي في تطوير Odoo. فكل ما يُخزَّن في النظام، من الـ Contacts والفواتير إلى المستخدمين والـ Views نفسها، يُخزَّن في Model. وكل ما سيبنيه الطالب في المقرر، من الواجهات والـ Permissions والتقارير، يُبنى فوق Models.

يعرض هذا الفصل طريقة تعريف Model في Python، وأنواع الـ Fields وخصائصها، والـ Fields التي يضيفها Odoo تلقائيًا. ثم يبني الـ Model الأول في المشروع: `hospital.patient`، ويتتبع أثره في PostgreSQL.

يقتصر الفصل على الـ Fields البسيطة. أما الـ Fields التي تربط Model بآخر فموضوع الفصل 12، والـ Computed Fields موضوع الفصل 16.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يعرّف Model في Python بالـ Attributes الأساسية `_name` و`_description` و`_order` و`_rec_name`.
2. يختار نوع الـ Field المناسب لكل بيان بحسب طبيعته.
3. يضبط Attributes الـ Field، ويميز بين الـ Attributes التي تؤثر في الـ Database وتلك التي تؤثر في الواجهة فقط.
4. يتنبأ بالـ Table والـ Columns التي يُنشئها الـ ORM من تعريف Model.

---

## Model

الـ Model في Odoo هو Python Class يرث من `models.Model`، ويمثل نوعًا من الـ Records، كالمرضى أو المواعيد. ويُنشئ الـ ORM لكل Model Table في PostgreSQL، يقابل كل Field فيه Column، ويقابل كل Record فيه Row.

```python
from odoo import fields, models


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    _description = "Patient"

    name = fields.Char(required=True)
```

يتضمن هذا التعريف ثلاثة عناصر:

- **اسم الـ Class:** `HospitalPatient`. لا يستخدمه Odoo للإشارة إلى الـ Model، ويُكتب بصيغة CamelCase وفق أعراف Python.
- **‏`_name`:** الاسم الذي يُعرف به الـ Model في كل مكان: في الكود، وفي الـ Views، وفي الـ Permissions. يُكتب بأحرف صغيرة ونقاط، ويبدأ عادة باسم الـ Module.
- **الـ Fields:** Class Attributes من أنواع `fields.*`، يمثل كل منها Column في الـ Table.

ويُشتق اسم الـ Table من `_name` باستبدال النقاط بشرطات سفلية: `hospital.patient` يصبح `hospital_patient`.

### أنواع الـ Models

يوفر Odoo ثلاثة أنواع من الـ Models:

| النوع | الاستخدام |
|---|---|
| `models.Model` | بيانات دائمة تُخزَّن في Table، وهو النوع الأساسي |
| `models.TransientModel` | بيانات مؤقتة تُحذف تلقائيًا بعد فترة، وتُستخدم في الـ Wizards، وهي نوافذ حوار تجمع مدخلات عملية واحدة (الفصل 20) |
| `models.AbstractModel` | ‏Model بلا Table، يُعرّف Fields وMethods مشتركة ترثها Models أخرى (الفصل 22) |

---

## Model Attributes

| الـ Attribute | الوظيفة | القيمة الافتراضية |
|---|---|---|
| `_name` | الاسم التقني للـ Model | — |
| `_description` | اسم مقروء يظهر للمستخدم في رسائل الخطأ والإعدادات | — |
| `_order` | الترتيب الافتراضي للـ Records عند البحث | `"id"` |
| `_rec_name` | الـ Field الذي يُعرض اسمًا للـ Record في الواجهة | ‏`"name"` إن وُجد |
| `_rec_names_search` | الـ Fields التي يُبحث فيها عند كتابة اسم الـ Record في Field يربط Record بآخر، كاختيار المريض في الموعد (الفصل 12) | — |
| `_table` | اسم الـ Table، إذا أريد تغييره عن الاسم المشتق | مشتق من `_name` |

**‏`_order`** تُكتب بصيغة الترتيب في SQL، ويمكن أن تضم أكثر من Field:

```python
_order = "name"                       # Alphabetical
_order = "create_date desc"           # Newest first
_order = "priority desc, name asc"    # Multiple fields
```

**‏`_rec_name`** تحدد ما يظهر عندما يُعرض الـ Record مختصرًا، كما في عنوان شاشته أو في Field يربطه بـ Record آخر. فإذا لم يكن في الـ Model Field اسمه `name`، ولم تُحدد `_rec_name`، يُعرض الـ Record بصيغة مثل `hospital.patient,5`.

---

## Fields

الـ Field يعرّف Element بيانات في الـ Model، ويُكتب بصيغة:

```python
field_name = fields.Type(attribute=value, ...)
```

اسم الـ Field هو اسم الـ Column في الـ Table، ويُكتب بأحرف صغيرة وشرطات سفلية، باللغة الإنجليزية. والـ Parameter الأول الموضعي في معظم الأنواع هو `string`، وهو العنوان الذي يظهر للمستخدم. فإذا لم يُحدَّد، يشتقه Odoo من اسم الـ Field: `birth_date` يصبح `Birth Date`.

```python
birth_date = fields.Date()                    # Label: "Birth Date"
birth_date = fields.Date("Date of Birth")     # Label: "Date of Birth"
```

---

## Field Types

### Basic Types

| النوع | البيان | الـ Column في PostgreSQL |
|---|---|---|
| `Char` | نص قصير من سطر واحد | `varchar` |
| `Text` | نص طويل متعدد الأسطر | `text` |
| `Html` | نص منسق يُحرَّر بمحرر نصوص | `text` |
| `Integer` | عدد صحيح | `int4` |
| `Float` | عدد عشري | ‏`float8`، أو `numeric` إذا حُددت دقة بالـ Attribute `digits` |
| `Monetary` | مبلغ مالي مرتبط بعملة | `numeric` |
| `Boolean` | قيمة منطقية | `bool` |
| `Date` | تاريخ | `date` |
| `Datetime` | تاريخ ووقت | `timestamp` |
| `Selection` | قيمة واحدة من قائمة محددة | `varchar` |
| `Binary` / `Image` | ملف أو صورة | تُخزَّن افتراضيًا في الـ Filestore، وهو مجلد على القرص خارج الـ Database |

### Selection

يُعرَّف الـ Selection بـ List من الـ Tuples، الأول في كل منها القيمة المخزنة، والثاني العنوان المعروض:

```python
blood_type = fields.Selection([
    ("a+", "A+"), ("a-", "A-"),
    ("b+", "B+"), ("b-", "B-"),
    ("ab+", "AB+"), ("ab-", "AB-"),
    ("o+", "O+"), ("o-", "O-"),
])
```

القيمة المخزنة هي ما يستخدمه الكود في المقارنات والبحث، ولذلك تُختار ثابتة لا تتغير، بينما يمكن تعديل العنوان وترجمته دون أثر على البيانات.

### ‏Float وMonetary

يقبل الـ `Float` الـ Attribute `digits` لتحديد الدقة بالصيغة `(total, decimals)`:

```python
weight = fields.Float(digits=(5, 2))   # Up to 999.99
```

أما المبالغ المالية فتُعرَّف بـ `Monetary`، ويرتبط كل منها بـ Field يحدد العملة، لأن دقة التقريب تختلف من عملة إلى أخرى. وسيظهر هذا النوع في الفصل 24 عند ربط المواعيد بالفواتير.

### ‏Date وDatetime

يُخزَّن الـ `Date` دون وقت، ويُخزَّن الـ `Datetime` في الـ Database بتوقيت UTC دائمًا، وتحوّله الواجهة إلى الـ Timezone للمستخدم عند العرض. ولهذه القاعدة أثر يجب مراعاته في الكود: أي مقارنة لـ `Datetime` في Python تُجرى بتوقيت UTC، لا بالتوقيت المحلي.

ولتاريخ اليوم Function مختلفة في كل حالة: `fields.Date.today` تُرجع التاريخ بتوقيت UTC، و`fields.Date.context_today` تُرجعه بالـ Timezone للمستخدم. والفرق يظهر في ساعات معينة، فمستخدم في الرياض (UTC+3) يسجّل مريضًا في الساعة 01:00 من صباح الثلاثاء يحصل من الأولى على تاريخ الاثنين. لذلك تُستخدم `context_today` للقيم الافتراضية التي يراها المستخدم، كما في قسم Default Values.

---

## Field Attributes

### Attributes تؤثر في البيانات

| الـ Attribute | الأثر |
|---|---|
| `required=True` | يمنع حفظ الـ Record دون قيمة، ويُطبَّق في الـ ORM والـ Database معًا |
| `default` | القيمة الافتراضية عند إنشاء الـ Record، ثابتة أو Function تُستدعى عند الإنشاء |
| `index` | إنشاء Index في الـ Database لتسريع البحث |
| `copy=False` | عدم نسخ القيمة عند تكرار الـ Record بالأمر Duplicate |
| `translate=True` | تخزين قيمة لكل لغة مفعلة، للـ Fields النصية |

يقبل `index` القيم التالية:

| القيمة | نوع الـ Index |
|---|---|
| ‏`True` أو `"btree"` | الـ Index القياسي، ويناسب البحث بالمساواة والترتيب |
| `"btree_not_null"` | ‏Index يستبعد القيم الفارغة، ويناسب الـ Fields التي تكون فارغة في أغلب الـ Records |
| `"trigram"` | ‏Index يناسب البحث الجزئي داخل النصوص |

### Attributes تؤثر في الواجهة

| الـ Attribute | الأثر |
|---|---|
| `string` | العنوان المعروض |
| `help` | نص يظهر عند تمرير المؤشر فوق العنوان |
| `readonly=True` | منع التعديل من الواجهة |

> [!IMPORTANT]
> الـ Attribute `readonly` تؤثر في الواجهة فقط. الكود يستطيع تعديل قيمة الـ Field حتى لو كان `readonly`، وكذلك أي برنامج خارجي يتصل بـ Odoo عبر الـ API. فإذا كان الهدف منع تعديل بيان لأسباب تتعلق بسلامة البيانات، فلا تكفي `readonly`، بل يحتاج الأمر Constraint في منطق الـ Model، كما يعرض الفصل 17.

### Default Values

يمكن أن تكون القيمة الافتراضية ثابتة أو Function. والـ Function تُستدعى عند إنشاء كل Record، فتناسب القيم التي تتغير:

```python
active = fields.Boolean(default=True)
registration_date = fields.Date(default=fields.Date.context_today)
```

> [!CAUTION]
> لا تُكتب القيمة الافتراضية المتغيرة باستدعاء مباشر، مثل `default=fields.Date.today()`. فهذا الاستدعاء يُنفَّذ مرة واحدة عند تحميل الـ Class، فتصبح القيمة تاريخ تشغيل الـ Server لكل الـ Records. الصحيح تمرير الـ Function نفسها دون أقواس.

---

## ‏Automatic وReserved Fields

### Automatic Fields

يضيف Odoo إلى كل Model مجموعة Fields دون أن يعرّفها المطور:

| الـ Field | المحتوى |
|---|---|
| `id` | المعرّف الرقمي الفريد للـ Record، وهو الـ Primary Key |
| ‏`create_uid` و`create_date` | المستخدم الذي أنشأ الـ Record، ووقت الإنشاء |
| ‏`write_uid` و`write_date` | آخر مستخدم عدّل الـ Record، ووقت آخر تعديل |
| `display_name` | الاسم المعروض للـ Record، ويُحسب من `_rec_name` |

هذه الـ Fields هي ما يحقق خاصية الـ Audit Trail التي وصفها الفصل 01 في أبسط صورها.

### Reserved Field Names

بعض أسماء الـ Fields لها سلوك خاص في Odoo إذا عُرّفت في الـ Model:

| الاسم | السلوك |
|---|---|
| `name` | يُستخدم اسمًا للـ Record إذا لم تُحدَّد `_rec_name` |
| `active` | إذا كانت قيمته `False`، يُخفى الـ Record من نتائج البحث افتراضيًا، ويظهر زر Archive في الواجهة |
| `sequence` | يُستخدم لترتيب الـ Records يدويًا بالسحب في القوائم |
| `state` | يُستخدم لحالة سير العمل، ويُعرض غالبًا بـ Status Bar، وهو شريط المراحل أعلى الـ Form (الفصل 18) |
| `company_id` | يربط الـ Record بشركة، ويُستخدم في قواعد تعدد الشركات (الفصل 25) |

الـ Field المسمى `active` يتيح الأرشفة بدل الحذف، وهي ممارسة مفضلة في أنظمة ERP. فالـ Record المؤرشف لا يظهر في الاستخدام اليومي، لكنه يبقى مرتبطًا بالـ Records التاريخية التي تشير إليه، كالمواعيد والفواتير السابقة.

---

## الـ Model المسمى hospital.patient

يبني هذا القسم الـ Model الأول في المشروع بالـ Fields الخاصة بالمريض التي حددها Project 1. أما بيانات الاتصال كالجوال والبريد، فستأتي من ربط المريض بـ `res.partner` في الفصل 12.

**`custom-addons/hospital/models/hospital_patient.py`**

```python
from odoo import fields, models


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    _description = "Patient"
    _order = "name"

    name = fields.Char(required=True, index="trigram")
    national_id = fields.Char(string="National ID", index=True, copy=False)
    birth_date = fields.Date()
    gender = fields.Selection([
        ("male", "Male"),
        ("female", "Female"),
    ])
    blood_type = fields.Selection([
        ("a+", "A+"), ("a-", "A-"),
        ("b+", "B+"), ("b-", "B-"),
        ("ab+", "AB+"), ("ab-", "AB-"),
        ("o+", "O+"), ("o-", "O-"),
    ])
    registration_date = fields.Date(default=fields.Date.context_today, readonly=True)
    note = fields.Text()
    active = fields.Boolean(default=True)
```

**`custom-addons/hospital/models/__init__.py`**

```python
from . import hospital_patient
```

ويجب أن يستورد الملف `custom-addons/hospital/__init__.py` مجلد `models` بالسطر `from . import models`، كما في الفصل 07. فإذا كان الملف فارغًا، لن يُحمَّل الـ Model ولن يظهر أي خطأ.

مبررات بعض القرارات في هذا التعريف:

- ‏`name` يحمل Index من نوع `trigram`، لأن البحث عن المريض بجزء من اسمه هو أكثر عمليات البحث تكرارًا.
- ‏`national_id` يحمل Index قياسيًا لأن البحث فيه يكون بالمساواة، و`copy=False` لأن رقم الهوية لا يتكرر بين مريضين، فلا يُنسخ عند تكرار الـ Record. وأما منع التكرار نفسه فConstraint يُضاف في الفصل 17.
- ‏`active` يتيح أرشفة ملف المريض بدل حذفه، فتبقى مواعيده السابقة مرتبطة به.

حدّث الـ Module:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_dev -u hospital --stop-after-init
```

أصبح الـ Model موجودًا بالـ Table الخاص به، لكنه ليس متاحًا لأي مستخدم بعد. ففي Odoo لا يصل المستخدم إلى أي Model إلا بـ Permission صريحة تمنحه إياها، ولم يُعرَّف للـ Model الجديد أي Permission حتى الآن. فأي كود يحاول قراءته باسم مستخدم، حتى `admin`، يُرفض برسالة تفيد بأنه لا يوجد Group يسمح بهذه العملية. ولن تظهر هذه الرسالة في الواجهة الآن لأنه لا توجد بعد شاشة تعرض المرضى، وستظهر حين تُبنى الشاشات في الفصل 11 إن لم تُضف الـ Permissions. وإضافة الـ Permissions موضوع الفصل التالي.

ويمكن التحقق من البيانات في هذه المرحلة من الـ Odoo Shell الذي عرضه الفصل 06، لأنه يعمل بـ Permissions الـ Superuser، أي المستخدم الداخلي الذي لا تُطبَّق عليه الـ Permissions:

```bash
.venv/bin/python odoo/odoo-bin shell -c config/odoo.conf -d hospital_dev
```

يوفر الـ Shell الـ Variable `env`، وهو مدخل الكود إلى كل الـ Models، ويشرحه الفصل 15 بالتفصيل:

```python
>>> env["hospital.patient"].create({"name": "Fahad Ahmed", "gender": "male"})
hospital.patient(1,)
>>> env.cr.commit()
```

لا يحفظ الـ Shell تغييراته في الـ Database تلقائيًا، فالسطر `env.cr.commit()` يثبّت الـ Transaction الحالية، ودونه يضيع الـ Record عند الخروج.

---

## ما يحدث في الـ Database

يمكن التحقق مما أنشأه الـ ORM مباشرة من PostgreSQL:

```bash
psql -h 127.0.0.1 -U odoo -W -d hospital_dev -c "\d hospital_patient"
```

| Column | Type |
|---|---|
| `id` | `integer` |
| `name` | `character varying` |
| `national_id` | `character varying` |
| `birth_date` | `date` |
| `gender` | `character varying` |
| `blood_type` | `character varying` |
| `registration_date` | `date` |
| `note` | `text` |
| `active` | `boolean` |
| `create_uid` | `integer` |
| `create_date` | `timestamp without time zone` |
| `write_uid` | `integer` |
| `write_date` | `timestamp without time zone` |

ويظهر في الناتج أيضًا الـ Primary Key على `id`، والـ Indexes على `name` و`national_id`، والـ Foreign Keys من `create_uid` و`write_uid` إلى Table المستخدمين.

وعند إضافة Field جديد لاحقًا وتحديث الـ Module، يضيف الـ ORM الـ Column إلى الـ Table. أما حذف Field من الكود فلا يحذف عموده من الـ Table تلقائيًا، فتبقى البيانات فيه إلى أن يُحذف صراحة. وهذا السلوك مقصود لحماية البيانات من الضياع بسبب خطأ في الكود.

---

## Summary

- الـ Model هو Python Class يرث من `models.Model`، ويُعرف بـ `_name`، ويقابله Table في PostgreSQL.
- ‏`_description` و`_order` و`_rec_name` تحدد الاسم المقروء والترتيب الافتراضي والاسم المعروض للـ Record.
- لكل نوع بيانات Field مناسب، والـ `Datetime` يُخزَّن بتوقيت UTC.
- ‏`required` و`index` و`default` و`copy` تؤثر في البيانات، و`readonly` و`string` و`help` تؤثر في الواجهة فقط.
- القيم الافتراضية المتغيرة تُمرَّر Function دون استدعائها.
- يضيف Odoo تلقائيًا `id` وFields الـ Audit، ولأسماء مثل `name` و`active` و`state` سلوك خاص.
- إضافة Field تضيف Column عند التحديث، وحذفه من الكود لا يحذف الـ Column.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Model | ‏Python Class يمثل نوعًا من الـ Records ويقابله Table في الـ Database |
| `_name` | الاسم التقني للـ Model |
| `_rec_name` | الـ Field الذي يُعرض اسمًا للـ Record |
| Field | Element بيانات في الـ Model يقابله Column في الـ Table |
| Selection | ‏Field تُختار قيمته من قائمة محددة |
| Default Value | قيمة تُعيَّن للـ Field عند إنشاء الـ Record |
| Index | بنية في الـ Database تسرّع البحث في Column |
| Automatic Fields | ‏Fields يضيفها Odoo لكل Model، مثل `id` و`create_date` |
| Reserved Fields | أسماء Fields لها سلوك خاص، مثل `active` و`state` |
| Archive | إخفاء الـ Record بجعل `active` بقيمة `False` بدل حذفه |
| TransientModel | ‏Model لبيانات مؤقتة تُحذف تلقائيًا |
| AbstractModel | ‏Model بلا Table يُستخدم لمشاركة الـ Fields والـ Methods |

---

## Review Questions

**1.** ما اسم الـ Table الذي يُنشئه Odoo للـ Model المسمى `hospital.prescription.line`؟

> [!success]- الإجابة
> ‏`hospital_prescription_line`، باستبدال النقاط في `_name` بشرطات سفلية.

**2.** اختر نوع الـ Field المناسب لكل بيان مما يلي: (أ) وزن المريض بالكيلوغرام، (ب) وقت بداية الموعد، (ج) تقرير الطبيب المنسق، (د) هل المريض مدخن.

> [!success]- الإجابة
> - أ) `Float` بدقة مناسبة، مثل `digits=(5, 2)`.
> - ب) `Datetime`.
> - ج) `Html`.
> - د) `Boolean`.

**3.** ما المشكلة في التعريف التالي؟

```python
appointment_date = fields.Date(default=fields.Date.today())
```

> [!success]- الإجابة
> الـ Function تُستدعى مرة واحدة عند تحميل الـ Class، فتصبح القيمة الافتراضية تاريخ تشغيل الـ Server لكل الـ Records التي تُنشأ بعده. الصحيح تمرير الـ Function دون استدعاء: `default=fields.Date.context_today`.

**4.** أضاف مطور `readonly=True` إلى الـ Field المسمى `national_id` ليمنع تغييره بعد التسجيل. هل يحقق ذلك الهدف؟

> [!success]- الإجابة
> لا. `readonly` تمنع التعديل من الواجهة فقط، ويبقى الكود والـ API قادرين على تعديله. منع التعديل فعليًا يحتاج Constraint في منطق الـ Model.

**5.** لماذا يُفضَّل الـ Field المسمى `active` على حذف Record المريض عندما يتوقف عن مراجعة المستشفى؟

> [!success]- الإجابة
> لأن الأرشفة تخفي الـ Record من الاستخدام اليومي مع إبقائه مرتبطًا بالـ Records التاريخية الخاصة به، كالمواعيد والفواتير والوصفات، بينما يؤدي الحذف إلى فقدان هذه الروابط.

**6.** حذف مطور Field من الـ Model وحدّث الـ Module. ما الذي يحدث للـ Column وبياناته في الـ Table؟

> [!success]- الإجابة
> يبقى الـ Column وبياناته في الـ Table، لأن الـ ORM لا يحذف الـ Columns تلقائيًا عند حذف الـ Field من الكود، حماية للبيانات من الضياع.

**7.** يُخزَّن موعد في الـ Field المسمى `start` بقيمة `2026-12-01 06:00:00`، والمستخدم في منطقة زمنية متقدمة على UTC بثلاث ساعات. ما الوقت الذي يراه المستخدم في الواجهة؟

> [!success]- الإجابة
> `09:00` في اليوم نفسه. القيمة مخزنة بتوقيت UTC، والواجهة تحولها إلى الـ Timezone للمستخدم عند العرض.

---

## Sources

- [Odoo 20 — ORM API: Models and Fields](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Server Framework 101: Models and Basic Fields](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/03_basicmodel.html)
- [Odoo 20 — `odoo/orm/fields.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/fields.py)
- [Odoo 20 — `odoo/orm/models.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/models.py)

---

**Previous:** [08 Data Files and External IDs](08%20Data%20Files%20and%20External%20IDs.md) · [Syllabus](../SYLLABUS.md) · **Next:** [10 Access Rights](10%20Access%20Rights.md)
