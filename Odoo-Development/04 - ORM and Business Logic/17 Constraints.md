---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 17 Constraints

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#مستويات حماية البيانات|مستويات حماية البيانات]]
- [[#SQL Constraints|SQL Constraints]]
- [[#Python Constraints|Python Constraints]]
- [[#حدود @api.constrains|حدود @api.constrains]]
- [[#منع الحذف|منع الحذف]]
- ‏[[#‏ValidationError وUserError|ValidationError وUserError]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

أظهرت الفصول السابقة أكثر من أداة تبدو وكأنها تحمي البيانات وهي لا تفعل: فالـ Attribute `readonly` تمنع التعديل من الواجهة فقط، والـ Domain على Many2one يقيد قائمة الاختيار فقط، والـ Onchange يعمل في الـ Form فقط. وكلها يمكن تجاوزها من الكود أو من الـ API أو من استيراد ملف.

يعرض هذا الفصل الأدوات التي تحمي البيانات فعلًا: **Constraints** تُفحص عند كل كتابة في الـ Database، مهما كان مصدرها. وبها يُبنى أهم Requirement في نظام المستشفى: منع حجز موعدين متداخلين للطبيب نفسه.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يميز بين أدوات الواجهة وأدوات حماية البيانات، ويختار الأداة المناسبة لكل قاعدة.
2. يعرّف SQL Constraints للقواعد التي تعبر عنها PostgreSQL، كالتفرد وشروط القيم.
3. يكتب Python Constraints للقواعد التي تحتاج منطقًا أو بيانات من Records أخرى.
4. يحدد الحالات التي لا يُستدعى فيها `@api.constrains`، ويعالجها.
5. يمنع حذف الـ Records بحسب حالتها بطريقة متوافقة مع إزالة الـ Module.

---

## مستويات حماية البيانات

| الأداة | أين تُطبَّق | هل تحمي من الكود والـ API |
|---|---|---|
| ‏`readonly` و`invisible` في الـ View | الواجهة | لا |
| ‏`domain` على Many2one | قائمة الاختيار في الواجهة | لا |
| Onchange | الـ Form | لا |
| ‏`required=True` على الـ Field | الـ ORM والـ Database | نعم |
| SQL Constraint | الـ Database | نعم |
| Python Constraint | الـ ORM عند الإنشاء والتعديل | نعم |

أدوات الواجهة توجه المستخدم وتحسن تجربته، لكنها ليست ضمانًا. وكل قاعدة لا يجوز أن تُخالف تُعرَّف بإحدى أدوات النصف الثاني من الجدول.

---

## SQL Constraints

الـ **SQL Constraint** Constraint تفرضه PostgreSQL نفسها على الـ Table. ويُعرَّف في Odoo 20 خاصيةً في الـ Model بالـ Class المسمى `models.Constraint`:

```python
from odoo import fields, models


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    # ...

    _national_id_unique = models.Constraint(
        "UNIQUE(national_id)",
        "A patient with this National ID already exists.",
    )
```

| الـ Element | المحتوى |
|---|---|
| اسم الـ Attribute | يبدأ بشرطة سفلية، ويُشتق منه اسم الـ Constraint في الـ Database |
| الـ Parameter الأول | تعريف الـ Constraint بصيغة SQL |
| الـ Parameter الثاني | الرسالة التي تظهر للمستخدم عند المخالفة |

وأكثر أنواعها استخدامًا:

| النوع | المثال | المعنى |
|---|---|---|
| `UNIQUE` | `UNIQUE(national_id)` | لا تتكرر القيمة بين الـ Records |
| ‏`UNIQUE` متعدد الـ Columns | `UNIQUE(doctor_id, start)` | لا يتكرر الزوج معًا |
| `CHECK` | `CHECK(duration > 0)` | يجب أن تحقق القيمة الشرط |

الـ Constraint `UNIQUE` لا يمنع تكرار القيم الفارغة في PostgreSQL، فيمكن أن يوجد عدة مرضى دون رقم هوية، ولا يتكرر رقم مسجل.

ولتعريف Constraint تفرد على جزء من الـ Records فقط، يُستخدم `models.UniqueIndex` بشرط `WHERE`:

```python
_national_id_active_unique = models.UniqueIndex(
    "(national_id) WHERE active IS TRUE",
    "An active patient with this National ID already exists.",
)
```

> [!NOTE]
> كانت هذه الـ Constraints تُعرَّف في Odoo 18 وما قبله بـ List واحدة اسمها `_sql_constraints`. وحل محلها في `saas-18.1` التعريف بالـ Attributes المستقلة `models.Constraint` و`models.Index` و`models.UniqueIndex`.

### متى يُضاف الـ Constraint إلى الـ Table

يُنشأ الـ Constraint في الـ Database عند تحديث الـ Module. فإذا كانت في الـ Table بيانات تخالفه، كمريضين برقم الهوية نفسه، يتعذر إنشاؤه، ويسجل Odoo رسالة خطأ في الـ Logs، ويكمل التحديث دون القيد. ولذلك تُصحح البيانات المخالفة قبل إضافة الـ Constraint، ثم يُحدَّث الـ Module مرة أخرى.

---

## Python Constraints

القواعد التي تحتاج منطقًا لا يعبر عنه شرط SQL بسيط، أو تحتاج بيانات من Records أخرى، تُكتب **Python Constraint**: Method بالـ Decorator المسمى `@api.constrains`، تفحص الـ Records وترفع `ValidationError` عند المخالفة:

```python
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HospitalPatient(models.Model):
    _name = "hospital.patient"
    # ...

    @api.constrains("birth_date")
    def _check_birth_date(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.birth_date and patient.birth_date > today:
                raise ValidationError(self.env._("The birth date cannot be in the future."))
```

يُستدعى الـ Method بعد الإنشاء أو التعديل على الـ Records التي تغيرت فيها الـ Fields المذكورة في الـ Decorator. وإذا رُفع Exception، تُلغى العملية كلها ولا يُحفظ شيء، لأنها تتم داخل Transaction واحدة.

---

## حدود @api.constrains

يوضح التوثيق الرسمي للـ Decorator حدّين يجب مراعاتهما:

**1. لا يدعم الـ Paths عبر العلاقات.** الـ Field المكتوب بالصيغة `patient_id.birth_date` يُتجاهل. فالـ Constraint يُفحص عند تغير الـ Fields في الـ Model نفسه فقط، ولا يُفحص عند تغير بيانات الـ Record المرتبط.

**2. يُستدعى فقط إذا ظهرت الـ Fields المذكورة في قيم `create` أو `write`.** فإذا أُنشئ Record دون تمرير قيمة لـ Field مذكور في الـ Constraint، لا يُفحص الـ Constraint عند الإنشاء. وهذا مهم في الـ Constraints التي تتحقق من **غياب** قيمة، إذ يمكن تجاوزها بعدم تمرير الـ Field أصلًا. وفي هذه الحالة تُستخدم `required=True`، أو يُفحص الشرط في `create` نفسها.

ويترتب على الحد الثاني أن الـ Constraint يُكتب على الـ Fields التي يحددها المستخدم مباشرة، لا على الـ Stored Computed Fields المشتقة منها. فConstraint يعتمد على `end` يُكتب بالـ Fields التي يُحسب منها: `start` و`duration`.

---

## منع الحذف

تحتاج بعض القواعد إلى منع حذف الـ Record بحسب حالته، كالموعد المنتهي الذي أصبح Record طبيًا. ويُستخدم لذلك الـ Decorator المسمى `@api.ondelete`:

```python
from odoo import api, models
from odoo.exceptions import UserError


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ... existing code ...

    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(appointment.state == "done" for appointment in self):
            raise UserError(self.env._("Completed appointments cannot be deleted."))
```

الـ Attribute `at_uninstall=False` تعني أن هذا الفحص لا يُنفَّذ عند إزالة الـ Module. فعند الإزالة يجب حذف كل Records الـ Module دون Exception، ولو مُنع الحذف حينها لبقيت بيانات متروكة في الـ Database. وهذا هو سبب تفضيل `@api.ondelete` على تعديل الـ Method المسماة `unlink` مباشرة.

ويُسمى الـ Method عرفًا بالصيغة `_unlink_except_<condition>` أو `_unlink_if_<condition>`.

---

## ‏ValidationError وUserError

| الـ Exception | الاستخدام |
|---|---|
| `ValidationError` | بيانات تخالف Constraint، ويُرفع من الـ Constraints |
| `UserError` | عملية لا يمكن تنفيذها في الحالة الحالية، كحذف موعد منتهٍ أو تأكيد موعد ملغى |
| `AccessError` | نقص الـ Permission، ويرفعه الـ ORM (الفصل 10) |

يعرض الـ Web Client هذه الـ Exceptions رسائل للمستخدم، ويلغي الـ ORM العملية كلها. وتُكتب الرسائل بـ `self.env._()` لتُترجم إلى لغة المستخدم، وهو ما يعرضه الفصل 33.

---

## تطبيق على المستشفى

### Constraints المريض

**‏`custom-addons/hospital/models/hospital_patient.py`** (الإضافات)

```python
from odoo import api, fields, models
from odoo.exceptions import ValidationError

class HospitalPatient(models.Model):
    _name = "hospital.patient"
    # ... existing code ...

    _national_id_unique = models.Constraint(
        "UNIQUE(national_id)",
        "A patient with this National ID already exists.",
    )

    @api.constrains("birth_date")
    def _check_birth_date(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.birth_date and patient.birth_date > today:
                raise ValidationError(self.env._("The birth date cannot be in the future."))
```

### منع تعارض المواعيد

يُعدّ موعدان للطبيب نفسه متعارضين إذا تداخلت فتراتهما، أي إذا بدأ كل منهما قبل انتهاء الآخر. ولا تُحتسب المواعيد الملغاة.

```mermaid
gantt
    dateFormat HH:mm
    axisFormat %H:%M
    section Doctor A
    Existing appointment   :a1, 09:00, 30m
    Conflict (starts before 09:30) :crit, a2, 09:15, 30m
    No conflict (starts at 09:30)  :a3, 09:30, 30m
```

*الشكل 17.1: الموعد الذي يبدأ قبل انتهاء موعد قائم للطبيب نفسه يتعارض معه.*

**‏`custom-addons/hospital/models/hospital_appointment.py`** (الإضافات)

```python
from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.fields import Domain

class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ... existing code ...

    _duration_positive = models.Constraint(
        "CHECK(duration > 0)",
        "The appointment duration must be positive.",
    )

    @api.constrains("doctor_id", "start", "duration", "state")
    def _check_doctor_availability(self):
        for appointment in self:
            if appointment.state == "cancelled":
                continue
            overlap = Domain.AND([
                Domain("id", "!=", appointment.id),
                Domain("doctor_id", "=", appointment.doctor_id.id),
                Domain("state", "!=", "cancelled"),
                Domain("start", "<", appointment.end),
                Domain("end", ">", appointment.start),
            ])
            if self.sudo().search_count(overlap, limit=1):
                raise ValidationError(self.env._(
                    "%(doctor)s already has an appointment overlapping %(start)s.",
                    doctor=appointment.doctor_id.name,
                    start=appointment._get_local_start_display(),
                ))

    @api.ondelete(at_uninstall=False)
    def _unlink_except_done(self):
        if any(appointment.state == "done" for appointment in self):
            raise UserError(self.env._("Completed appointments cannot be deleted."))
```

تفاصيل التصميم:

- **شرط التداخل:** الموعد القائم يتعارض إذا بدأ قبل انتهاء الموعد الجديد، وانتهى بعد بدايته. والمقارنة الصارمة `<` و`>` تسمح بموعدين متتاليين، ينتهي أحدهما في اللحظة التي يبدأ فيها الآخر.
- **‏`sudo`:** يحتاج الفحص إلى رؤية كل مواعيد الطبيب، بما فيها ما قد لا يراه المستخدم الحالي بعد تطبيق Permissions الفصل 25. ولا يُعاد من هذا البحث إلى المستخدم إلا العدد، تطبيقًا لقواعد الفصل 15.
- **‏`limit=1`:** يكفي وجود تعارض واحد، فلا حاجة لعدّ كل التعارضات.
- **الـ Fields في الـ Decorator:** `start` و`duration` بدل `end`، لأن `end` Computed Field لا يظهر في قيم `create` و`write`. و`state` لأن إعادة تفعيل موعد ملغى قد تجعله متعارضًا.
- **الرسالة:** تعرض اسم الطبيب ووقت الموعد بتوقيت المستخدم، باستخدام الـ Method التي بناها الفصل 15. وتمرَّر القيم Parameters مسماة إلى `self.env._()`، فتبقى قابلة للترجمة.

> [!NOTE]
> يفحص هذا الـ Constraint التعارض بعد حفظ الـ Record في الـ Transaction، فإذا أنشأ مستخدمان في اللحظة نفسها موعدين متعارضين، قد ينجح الاثنان في حالات نادرة لأن كلًا منهما لا يرى الآخر قبل الحفظ. والضمان الكامل لهذه الحالة يكون بـ Constraint على مستوى PostgreSQL من نوع Exclusion Constraint، وهو خارج نطاق المقرر. أما في الاستخدام المعتاد فيكفي Constraint Python.

---

## Summary

- أدوات الواجهة توجه المستخدم ولا تحمي البيانات، والحماية تكون بـ `required` والـ Constraints.
- الـ SQL Constraints تُعرَّف في Odoo 20 بـ `models.Constraint` و`models.UniqueIndex`، وتفرضها PostgreSQL.
- الـ Python Constraints تُكتب بـ `@api.constrains` وترفع `ValidationError`، وتُلغى العملية كلها عند المخالفة.
- ‏`@api.constrains` لا يدعم الـ Paths عبر العلاقات، ولا يُستدعى إلا إذا ظهرت الـ Fields المذكورة في قيم الكتابة.
- يُمنع الحذف بحسب الحالة بـ `@api.ondelete(at_uninstall=False)`، فلا يعيق إزالة الـ Module.
- يُبنى منع تعارض المواعيد بـ Constraint Python يبحث عن التداخل بـ `sudo` ولا يكشف إلا وجوده.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Constraint | قاعدة تُفحص عند كل كتابة في البيانات |
| SQL Constraint | Constraint تفرضه PostgreSQL على الـ Table |
| `UNIQUE` | Constraint يمنع تكرار القيمة |
| `CHECK` | Constraint يشترط تحقق Expression على القيم |
| Python Constraint | ‏Method بـ `@api.constrains` تفحص القيم بعد الكتابة |
| `ValidationError` | Exception يُرفع عند مخالفة البيانات لـ Constraint |
| `UserError` | Exception يُرفع عندما لا يمكن تنفيذ العملية في الحالة الحالية |
| `@api.ondelete` | ‏Decorator لـ Method تمنع الحذف بحسب شروط |
| Overlap | تداخل فترتين زمنيتين |

---

## Review Questions

**1.** جعل مطور رقم هوية المريض `readonly` في الـ View، ووضع Onchange يحذر من تكراره. هل يضمن ذلك عدم التكرار؟ وما البديل؟

> [!success]- الإجابة
> لا. الأداتان تعملان في الواجهة وحدها، ويمكن إنشاء مريض برقم مكرر من الكود أو الـ API أو الـ Import. البديل SQL Constraint من نوع `UNIQUE(national_id)`.

**2.** أُضيف الـ Constraint `UNIQUE(national_id)` إلى Module على Database فيها مريضان برقم الهوية نفسه. ما الذي يحدث عند التحديث؟

> [!success]- الإجابة
> يتعذر على PostgreSQL إنشاء الـ Constraint بسبب البيانات المخالفة، فيسجل Odoo خطأ في الـ Logs ويكمل التحديث دون القيد. يجب تصحيح البيانات المكررة ثم تحديث الـ Module مرة أخرى.

**3.** كتب مطور الـ Constraint التالي ليمنع حجز موعد لمريض مؤرشف، لكنه لم يعمل عند أرشفة مريض له مواعيد قادمة. لماذا؟

```python
@api.constrains("patient_id.active")
def _check_patient_active(self):
    ...
```

> [!success]- الإجابة
> ‏`@api.constrains` لا يدعم الـ Paths عبر العلاقات، فيتجاهل `patient_id.active`. ولو كُتب على `patient_id` لفُحص عند تغيير مريض الموعد فقط، لا عند أرشفة المريض. فحص هذه الحالة يكون بـ Constraint في الـ Model المسمى `hospital.patient` على `active`، يتحقق من المواعيد القادمة.

**4.** لماذا يذكر Constraint التعارض `start` و`duration` في الـ Decorator بدل `end`، مع أن الشرط يستخدم `end`؟

> [!success]- الإجابة
> لأن `@api.constrains` لا يُستدعى إلا إذا ظهرت الـ Fields المذكورة في قيم `create` أو `write`. و`end` Computed Field لا يمرره المستخدم في هذه القيم، فلو ذُكر وحده لما فُحص الـ Constraint. أما `start` و`duration` فهما ما يحدده المستخدم ويتغير `end` بتغيرهما.

**5.** موعد قائم من 09:00 إلى 09:30. هل يتعارض معه موعد جديد للطبيب نفسه يبدأ 09:30 ومدته نصف ساعة؟ وموعد يبدأ 08:45 ومدته نصف ساعة؟

> [!success]- الإجابة
> الأول لا يتعارض: الموعد الجديد من 09:30 إلى 10:00، والقائم يبدأ 09:00 قبل نهاية الجديد، لكنه ينتهي 09:30، والشرط `end > start` غير متحقق لأن 09:30 ليست أكبر من 09:30.
>
> والثاني يتعارض: الموعد الجديد من 08:45 إلى 09:15، والقائم يبدأ 09:00 قبل نهاية الجديد، وينتهي 09:30 بعد بدايته، فيتحقق الشرطان.

**6.** لماذا يُفضَّل `@api.ondelete(at_uninstall=False)` على تعديل `unlink` لمنع حذف المواعيد المنتهية؟

> [!success]- الإجابة
> لأن تعديل `unlink` يمنع الحذف أيضًا عند إزالة الـ Module، فتبقى Records متروكة في الـ Database. أما `@api.ondelete` بـ `at_uninstall=False` فلا يُنفَّذ عند الإزالة، فتُحذف كل Records الـ Module كما يجب.

---

## Sources

- [Odoo 20 — ORM API: Constraints and Indexes](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Server Framework 101: Constraints](https://www.odoo.com/documentation/20.0/developer/tutorials/server_framework_101/10_constraints.html)
- [Odoo 20 — `odoo/orm/table_objects.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/table_objects.py)
- [Odoo 20 — `odoo/orm/decorators.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/decorators.py)
- [PostgreSQL — Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)

---

**Previous:** [16 Computed and Related Fields](16%20Computed%20and%20Related%20Fields.md) · [Syllabus](../SYLLABUS.md) · **Next:** [18 Business Workflows](18%20Business%20Workflows.md)
