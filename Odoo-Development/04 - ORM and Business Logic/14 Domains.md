---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 14 Domains

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Domain|Domain]]
- [[#Operators|Operators]]
- [[#Logical Operators|Logical Operators]]
- [[#المسارات عبر العلاقات|المسارات عبر العلاقات]]
- [[#Relative Dates|Relative Dates]]
- [[#Domain API|Domain API]]
- [[#أين تُستخدم الـ Domains|أين تُستخدم الـ Domains]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

ظهرت الـ Domains في الفصول السابقة في أكثر من موضع: في `search`، وفي الـ Filters، وفي الـ Action. وهي اللغة التي يعبّر بها Odoo عن أي شرط على السجلات، في كل طبقات النظام: في كود Python، وفي ملفات XML، وفي الواجهة، وفي الصلاحيات، وفي الـ API.

يعرض هذا الفصل صياغة الـ Domains: الشروط وأنواع المقارنة، وطريقة جمع الشروط، والتنقل عبر العلاقات، والتواريخ النسبية. ثم يعرض الـ `Domain` API الذي يتيحه Odoo 20 لبناء الشروط ودمجها في Python بأمان.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب Domain يعبر عن شرط مركب بالصيغة القياسية في Odoo.
2. يختار الـ Operator المناسب لكل نوع من المقارنات.
3. يكتب شروطًا تمتد عبر الـ Relational Fields.
4. يقرأ Domain مكتوبًا بالصيغة البادئة (Prefix Notation) ويحوله إلى عبارة منطقية.
5. يبني الـ Domains ويدمجها في Python باستخدام الـ `Domain` API.

---

## Domain

الـ **Domain** قائمة من الشروط، وكل شرط Tuple من ثلاثة عناصر:

```python
[("gender", "=", "female"), ("blood_type", "in", ["o+", "o-"])]
```

| العنصر | المحتوى |
|---|---|
| الأول | اسم الـ Field، أو مسار عبر العلاقات مثل `patient_id.gender` |
| الثاني | الـ Operator |
| الثالث | القيمة التي يُقارن بها |

والشروط المتجاورة في القائمة تُجمع افتراضيًا بـ AND. فالـ Domain السابق يعني: المريضات اللاتي فصيلة دمهن O موجبة أو سالبة. والقائمة الفارغة `[]` تعني كل السجلات.

---

## Operators

### المقارنة

| الـ Operator | المعنى |
|---|---|
| `=` و`!=` | يساوي، لا يساوي |
| `>` و`>=` و`<` و`<=` | المقارنات الترتيبية |
| ‏`in` و`not in` | القيمة ضمن قائمة، أو ليست ضمنها |
| `=?` | يساوي إذا كانت القيمة محددة، ويُهمَل الشرط إذا كانت القيمة `False` أو `None` |

### النصوص

| الـ Operator | المعنى |
|---|---|
| `like` / `not like` | يحتوي النص، مع مراعاة حالة الأحرف |
| `ilike` / `not ilike` | يحتوي النص، دون مراعاة حالة الأحرف |
| `=like` / `=ilike` | مطابقة بنمط SQL، حيث `%` أي عدد من الحروف و`_` حرف واحد |

الـ Operator الأكثر استخدامًا في البحث هو `ilike`، فالشرط `("name", "ilike", "fahad")` يطابق `Fahad Ahmed` و`Yousef Al-Fahad`.

### القيم الفارغة

يُعبَّر عن القيمة غير المعيّنة بـ `False`:

```python
[("birth_date", "=", False)]      # Patients without a birth date
[("partner_id", "!=", False)]     # Patients linked to a contact
```

### الـ Relational Fields

| الـ Operator | المعنى |
|---|---|
| `=` و`in` مع معرفات | الربط بسجل أو سجلات محددة |
| `any` / `not any` | يوجد سجل مرتبط يحقق Domain فرعيًا، أو لا يوجد |
| `child_of` / `parent_of` | السجل أو أحد فروعه، أو أحد أصوله، في الـ Models الهرمية |

يقبل `any` Domain كاملًا قيمةً له، فيتيح التعبير عن شروط على السجلات المرتبطة:

```python
# Doctors who have at least one confirmed appointment tomorrow
[("appointment_ids", "any", [
    ("state", "=", "confirmed"),
    ("start", ">=", "today +1d"),
    ("start", "<", "today +2d"),
])]
```

---

## Logical Operators

لجمع الشروط بغير AND، تُستخدم ثلاثة Operators منطقية تُكتب **قبل** الشروط التي تعمل عليها، وهي صيغة تسمى **Prefix Notation** أو Polish Notation:

| الـ Operator | العدد | المعنى |
|---|---|---|
| `"&"` | شرطان | ‏AND، وهو الافتراضي فلا يُكتب غالبًا |
| `"\|"` | شرطان | OR |
| `"!"` | شرط واحد | NOT |

```python
# gender = female OR blood_type = o-
["|", ("gender", "=", "female"), ("blood_type", "=", "o-")]

# state = confirmed AND (doctor = 1 OR doctor = 2)
[("state", "=", "confirmed"), "|", ("doctor_id", "=", 1), ("doctor_id", "=", 2)]

# A OR B OR C
["|", "|", A, B, C]
```

يعمل كل Operator على العنصرين التاليين له مباشرة، والعنصر قد يكون شرطًا أو تعبيرًا منطقيًا كاملًا. ولقراءة Domain مركب، يُعالج من اليمين: يُستبدل كل Operator والشرطان بعده بنتيجتهما، حتى لا يبقى إلا تعبير واحد.

**مثال:** `["|", "&", A, B, C]`

1. ‏`"&", A, B` يصبح `(A AND B)`.
2. ‏`"|", (A AND B), C` يصبح `(A AND B) OR C`.

> [!TIP]
> الشرط `("doctor_id", "in", [1, 2])` أوضح من `["|", ("doctor_id", "=", 1), ("doctor_id", "=", 2)]` ويؤدي المعنى نفسه. يُلجأ إلى `"|"` عندما تكون الشروط على Fields مختلفة.

---

## المسارات عبر العلاقات

يمكن أن يكون العنصر الأول في الشرط مسارًا يتبع الـ Relational Fields بنقاط:

```python
# Appointments of female patients
[("patient_id.gender", "=", "female")]

# Appointments with a cardiologist
[("doctor_id.specialty_ids.name", "=", "Cardiology")]
```

يحوّل الـ ORM هذه المسارات إلى استعلامات فرعية أو Joins في SQL. وعندما يمر المسار عبر One2many أو Many2many، يتحقق الشرط إذا حققه **أي** سجل مرتبط، فالشرط الثاني يطابق الموعد إذا كان أحد تخصصات الطبيب Cardiology.

وفي الشروط المتعددة على السجل المرتبط نفسه يختلف المساران التاليان في المعنى:

```python
# (1) Some appointment is confirmed, and some appointment (possibly another) is tomorrow
[("appointment_ids.state", "=", "confirmed"), ("appointment_ids.start", ">=", "today +1d")]

# (2) The same appointment is confirmed and tomorrow
[("appointment_ids", "any", [("state", "=", "confirmed"), ("start", ">=", "today +1d")])]
```

الأول قد يطابق طبيبًا له موعد مؤكد في الماضي وموعد غير مؤكد غدًا. أما الثاني فيشترط أن يتحقق الشرطان في موعد واحد. ولذلك يُستخدم `any` كلما ارتبطت الشروط بالسجل المرتبط نفسه.

---

## Relative Dates

يقبل Odoo 20 في شروط الـ `Date` والـ `Datetime` قيمًا نسبية نصية، تُحسب عند تنفيذ البحث بحسب المنطقة الزمنية للمستخدم:

| القيمة | المعنى |
|---|---|
| `"today"` | بداية اليوم الحالي |
| `"now"` | اللحظة الحالية |
| `"today +1d"` | بداية الغد |
| `"today -7d"` | قبل أسبوع |
| `"today =1d"` | أول يوم في الشهر الحالي |
| `"today +1m =1d"` | أول يوم في الشهر التالي |
| `"today =week_start"` | أول يوم في الأسبوع الحالي بحسب لغة المستخدم |

ووحداتها: `d` للأيام، و`w` للأسابيع، و`m` للأشهر، و`y` للسنوات، و`H` و`M` و`S` للساعات والدقائق والثواني. والعلامة `+` أو `-` تضيف أو تطرح، والعلامة `=` تعيّن قيمة الجزء.

```python
# Today's appointments, in the user's timezone
[("start", ">=", "today"), ("start", "<", "today +1d")]
```

تحل هذه الصيغة مشكلة أشار إليها الفصل 13: حساب حدود اليوم بتوقيت المستخدم بدل UTC. وتعمل أيضًا في ملفات XML، فتناسب Filters مثل "مواعيد اليوم" التي يجب أن تُحسب عند كل استخدام لا عند تحميل الـ View.

---

## Domain API

الـ Domain قائمة Python، ويمكن بناؤه بتركيب القوائم. لكن دمج Domain مع آخر بـ OR يدويًا عرضة للخطأ، لأنه يتطلب وضع `"|"` في الموضع الصحيح. ويوفر Odoo 20 الـ Class المسمى `Domain` لبناء الشروط ودمجها:

```python
from odoo.fields import Domain

female = Domain("gender", "=", "female")
o_negative = Domain("blood_type", "=", "o-")

female & o_negative           # AND
female | o_negative           # OR
~female                       # NOT

Domain.AND([d1, d2, d3])      # AND of a list
Domain.OR([d1, d2, d3])       # OR of a list
Domain(existing_list_domain)  # Wrap a list domain
```

يقبل `search` وبقية الـ Methods الـ `Domain` مباشرة مثل القائمة. ويوفر Odoo أيضًا `Domain.TRUE` و`Domain.FALSE` لشرطين يطابقان كل السجلات أو لا شيء، وهما مفيدان عند بناء شرط بالتدريج:

```python
def _get_search_domain(self, doctor=None, states=None):
    domain = Domain.TRUE
    if doctor:
        domain &= Domain("doctor_id", "=", doctor.id)
    if states:
        domain &= Domain("state", "in", states)
    return domain
```

> [!NOTE]
> الـ `Domain` API حديث في Odoo. وفي الإصدارات السابقة كانت الـ Domains تُدمج بـ `odoo.osv.expression.AND` و`expression.OR`، وهذه الواجهة لم تعد موجودة في Odoo 20، فالكود المنقول من إصدار قديم يحتاج تعديلًا.

---

## أين تُستخدم الـ Domains

| الموضع | المثال |
|---|---|
| ‏`search` و`search_count` في Python | `self.search([("state", "=", "draft")])` |
| الـ Window Action | `<field name="domain">[...]</field>` |
| الـ Filters في الـ Search View | `<filter domain="[...]"/>` |
| تقييد الاختيار في Many2one | `fields.Many2one(..., domain="[...]")` |
| الصلاحيات على مستوى السجل | العمود `domain` في `ir.access.csv` (الفصل 25) |
| الـ API الخارجي | معامل البحث في الاستدعاءات (الفصل 28) |

في ملفات XML والخصائص النصية يُكتب الـ Domain نصًا يُقيَّم عند الاستخدام، فيمكن أن يشير إلى قيم من السياق، مثل `uid` للمستخدم الحالي، أو إلى Fields في السجل المعروض. فالـ Domain التالي على Many2one يقصر اختيار الطبيب على من يحمل التخصص المحدد في Field آخر بالسجل نفسه (مثال توضيحي يفترض وجود Many2one اسمه `specialty_id` في الموعد، ولا يُضاف إلى المشروع):

```python
doctor_id = fields.Many2one(
    "hospital.doctor",
    domain="[('specialty_ids', 'in', specialty_id)]",
)
```

---

## تطبيق على المستشفى

### ‏Filters المواعيد

يُستبدل محتوى العنصر `<search>` في الـ Search View الذي بناه الفصل 12 (السجل `hospital_appointment_view_search`) بما يلي:

**‏`custom-addons/hospital/views/hospital_appointment_views.xml`** (تعديل الـ Search View)

```xml
<search>
    <field name="name"/>
    <field name="patient_id"/>
    <field name="doctor_id"/>
    <separator/>
    <filter name="filter_today" string="Today"
            domain="[('start', '>=', 'today'), ('start', '&lt;', 'today +1d')]"/>
    <filter name="filter_this_week" string="This Week"
            domain="[('start', '>=', 'today =week_start'), ('start', '&lt;', 'today =week_start +7d')]"/>
    <separator/>
    <filter name="filter_open" string="Open"
            domain="[('state', 'in', ['draft', 'confirmed'])]"/>
    <filter name="filter_my" string="My Appointments"
            domain="[('doctor_id.user_id', '=', uid)]"/>
    <separator/>
    <filter name="group_doctor" string="Doctor" context="{'group_by': 'doctor_id'}"/>
    <filter name="group_state" string="Status" context="{'group_by': 'state'}"/>
    <filter name="group_day" string="Day" context="{'group_by': 'start:day'}"/>
</search>
```

يُكتب الحرف `<` في XML بالصيغة `&lt;`، لأن `<` يبدأ عنصرًا في XML. والـ Filter المسمى My Appointments يستخدم `uid` ليعرض لكل طبيب مواعيده عبر حساب الدخول المرتبط به.

وفي الـ Action المسمى `hospital_appointment_action` في الملف نفسه، يُضاف السطر التالي ليُفعَّل Filter اليوم افتراضيًا عند فتح القائمة:

```xml
<field name="context">{'search_default_filter_today': 1}</field>
```

### البحث المتقدم في الكود

تُضاف إلى الطبيب Method جديدة تبني شرطها بالتدريج باستخدام الـ `Domain` API، بجانب الـ Method المسماة `_get_appointments_for_day` التي بناها الفصل 13:

**`custom-addons/hospital/models/hospital_doctor.py`**

```python
from odoo import api, fields, models
from odoo.fields import Domain


class HospitalDoctor(models.Model):
    # ... fields from chapter 12 and methods from chapter 13 ...

    def _get_open_appointments(self, date_from=None, date_to=None):
        """Draft or confirmed appointments of these doctors, optionally within a period."""
        domain = Domain("doctor_id", "in", self.ids) & Domain("state", "in", ["draft", "confirmed"])
        if date_from:
            domain &= Domain("start", ">=", date_from)
        if date_to:
            domain &= Domain("start", "<", date_to)
        return self.env["hospital.appointment"].search(domain, order="start")
```

```python
>>> doctors._get_open_appointments("today", "today +1d")
hospital.appointment(9, 11)
```

---

## Summary

- الـ Domain قائمة شروط، وكل شرط Tuple من Field وOperator وقيمة، والشروط المتجاورة تُجمع بـ AND.
- ‏`ilike` للبحث النصي، و`in` للقوائم، و`False` للقيم الفارغة، و`any` للشروط على السجلات المرتبطة.
- الـ Operators المنطقية `"&"` و`"|"` و`"!"` تُكتب قبل الشروط بصيغة Prefix Notation.
- الشروط عبر One2many وMany2many تتحقق إذا حققها أي سجل، و`any` يضمن أن الشروط تخص السجل نفسه.
- التواريخ النسبية مثل `"today +1d"` تُحسب عند البحث بتوقيت المستخدم.
- الـ `Domain` API في Odoo 20 يبني الشروط ويدمجها بـ `&` و`|` و`~`.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Domain | قائمة شروط تحدد مجموعة من السجلات |
| Condition | شرط واحد بصيغة `(field, operator, value)` |
| Operator | نوع المقارنة في الشرط، مثل `=` و`ilike` و`in` |
| Prefix Notation | كتابة الـ Operator المنطقي قبل الشروط التي يعمل عليها |
| Field Path | مسار يتبع الـ Relational Fields بنقاط في الشرط |
| `any` | ‏Operator يتحقق من وجود سجل مرتبط يحقق Domain فرعيًا |
| Relative Date | قيمة تاريخ نصية تُحسب عند التنفيذ، مثل `"today +1d"` |
| `Domain` API | الـ Class الذي يبني الـ Domains ويدمجها في Python |

---

## Review Questions

**1.** اكتب Domain للمرضى الذين لا يملكون تاريخ ميلاد، أو الذين سُجلوا قبل أكثر من سنة.

> [!success]- الإجابة
> ```python
> ["|", ("birth_date", "=", False), ("registration_date", "<", "today -1y")]
> ```

**2.** حوّل الـ Domain التالي إلى عبارة منطقية:

```python
["!", "|", ("state", "=", "done"), ("state", "=", "cancelled")]
```

> [!success]- الإجابة
> ‏`NOT (state = done OR state = cancelled)`، أي المواعيد التي ليست منتهية ولا ملغاة. ويُكتب بصورة أوضح: `[("state", "not in", ["done", "cancelled"])]`.

**3.** ما الفرق بين الـ Domain الأول والثاني فيما يلي على الـ Model المسمى `hospital.patient`؟

```python
[("appointment_ids.state", "=", "done"), ("appointment_ids.doctor_id", "=", 5)]
[("appointment_ids", "any", [("state", "=", "done"), ("doctor_id", "=", 5)])]
```

> [!success]- الإجابة
> الأول يطابق المريض الذي له موعد منتهٍ، وله موعد مع الطبيب `5`، وقد يكونان موعدين مختلفين. الثاني يشترط موعدًا واحدًا منتهيًا ومع الطبيب `5`.

**4.** في Filter داخل XML، لماذا يُفضَّل الشرط `("start", ">=", "today")` على كتابة تاريخ بداية اليوم قيمةً ثابتة محسوبة مسبقًا؟

> [!success]- الإجابة
> لأن القيمة النسبية تُحسب عند كل بحث، وبحسب المنطقة الزمنية للمستخدم. أما القيمة المحسوبة مسبقًا فتكون ثابتة، وتُحسب عادة بتوقيت UTC، فتعطي حدود يوم خاطئة للمستخدمين في المناطق الزمنية الأخرى.

**5.** يبني مطور Domain من شرطين محفوظين في متغيرين `a` و`b`، ويريد السجلات التي تحقق أحدهما. ما الخطأ في `a + b`؟ وما البديل؟

> [!success]- الإجابة
> جمع القائمتين يضع شروطهما متجاورة، فتُجمع بـ AND لا OR. البديل `Domain(a) | Domain(b)`، أو `Domain.OR([a, b])`.

**6.** اكتب Filter في XML يعرض مواعيد الشهر الحالي.

> [!success]- الإجابة
> ```xml
> <filter name="filter_this_month" string="This Month"
>         domain="[('start', '>=', 'today =1d'), ('start', '&lt;', 'today =1d +1m')]"/>
> ```

---

## Sources

- [Odoo 20 — ORM API: Domains](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — ORM Changelog](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm/changelog.html)
- [Odoo 20 — `odoo/orm/domains.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/domains.py)
- [Odoo 20 — `odoo/tools/date_utils.py`](https://github.com/odoo/odoo/blob/20.0/odoo/tools/date_utils.py)

---

**Previous:** [13 The ORM and Recordsets](13%20The%20ORM%20and%20Recordsets.md) · [Syllabus](../SYLLABUS.md) · **Next:** [15 Environment and Context](15%20Environment%20and%20Context.md)
