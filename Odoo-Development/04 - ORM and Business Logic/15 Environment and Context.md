---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 4
kind: chapter
status: complete
---
# 15 Environment and Context

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#Environment|Environment]]
- [[#مكونات الـ Environment|مكونات الـ Environment]]
- [[#Context|Context]]
- [[#مفاتيح الـ Context الشائعة|مفاتيح الـ Context الشائعة]]
- [[#تغيير الـ Environment|تغيير الـ Environment]]
- ‏[[#‏sudo ومخاطره|sudo ومخاطره]]
- [[#المنطقة الزمنية|المنطقة الزمنية]]
- [[#Direct SQL|Direct SQL]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

كل Recordset في Odoo يحمل معه **Environment**: من المستخدم الذي يعمل باسمه؟ وفي أي شركة؟ وبأي لغة؟ وهل يتجاوز الصلاحيات؟ وتحدد هذه المعلومات نتيجة كل عملية على الـ Recordset، فالبحث نفسه قد يُرجع نتائج مختلفة لمستخدمين مختلفين، والـ Field النصي نفسه قد يُرجع قيمة مختلفة بلغتين.

يعرض هذا الفصل مكونات الـ Environment، والـ **Context** الذي ينقل قيمًا تؤثر في سلوك العمليات، وطريقة تغييرهما لتنفيذ عملية بمستخدم آخر أو صلاحيات أعلى، مع ما يحمله ذلك من مخاطر.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يحدد مكونات الـ Environment ويستخدمها للوصول إلى المستخدم والشركة واللغة والـ Models.
2. يستخدم مفاتيح الـ Context الشائعة للتحكم في سلوك البحث والقيم الافتراضية واللغة.
3. يغيّر الـ Environment بـ `with_context` و`with_user` و`with_company` و`sudo`.
4. يقيّم مخاطر `sudo` في سياق محدد، ويقصر استخدامه على ما يلزم.
5. يعالج قيم الـ Datetime بحسب المنطقة الزمنية للمستخدم.

---

## Environment

الـ **Environment** (`self.env`) كائن مرتبط بكل Recordset، ويجمع البيانات التي تتم في إطارها العمليات: الـ Database Cursor، والمستخدم، والـ Context، ومؤشرًا لتجاوز الصلاحيات. ويُستخدم أيضًا بوصفه نقطة الوصول إلى أي Model:

```python
patients = self.env["hospital.patient"]
```

يرث كل Recordset يُحصل عليه بهذه الطريقة Environment الـ Recordset الذي جاء منه. فإذا كان الكود يعمل باسم موظف استقبال، فإن كل بحث يُنفَّذ من `self.env` يخضع لصلاحياته.

---

## مكونات الـ Environment

| الخاصية | المحتوى |
|---|---|
| `env.user` | المستخدم الحالي، Recordset من `res.users` |
| `env.uid` | معرّف المستخدم الحالي |
| `env.company` | الشركة الحالية، أي الشركة النشطة في الواجهة |
| `env.companies` | كل الشركات المفعلة للمستخدم في الجلسة |
| `env.context` | الـ Context، وهو `dict` للقراءة فقط |
| `env.lang` | لغة الـ Context الحالية |
| `env.tz` | المنطقة الزمنية للمستخدم |
| `env.su` | ‏`True` إذا كانت العمليات تتجاوز الصلاحيات |
| `env.cr` | الـ Database Cursor |
| `env.ref(xml_id)` | السجل الذي يحمل الـ External ID المحدد |
| `env._(text)` | ترجمة النص إلى لغة المستخدم |
| ‏`env.is_admin()` و`env.is_system()` | هل المستخدم من مديري النظام |

ويُستخدم `env.ref` للإشارة إلى سجلات معرّفة في ملفات البيانات، كالـ Groups:

```python
receptionist_group = self.env.ref("hospital.group_hospital_receptionist")
is_receptionist = self.env.user.has_group("hospital.group_hospital_receptionist")
```

> [!NOTE]
> كانت هذه البيانات تُقرأ في إصدارات سابقة بالخصائص المختصرة `self._cr` و`self._uid` و`self._context`. وقد أُعلن عن إيقافها في Odoo 19، والصيغة المعتمدة `self.env.cr` و`self.env.uid` و`self.env.context`.

---

## Context

الـ **Context** `dict` يرافق الـ Environment، ويحمل قيمًا تؤثر في سلوك العمليات دون أن تكون جزءًا من البيانات. ويبدأ من الواجهة، إذ يرسل الـ Web Client مع كل طلب Context يحتوي لغة المستخدم ومنطقته الزمنية والشركات المفعلة، ثم يضاف إليه ما تحدده الـ Actions والـ Views والكود.

الـ Context غير قابل للتعديل المباشر، فلا يُكتب `self.env.context["key"] = value`. بل يُنشأ Recordset جديد بـ Context معدّل، كما يعرض قسم تغيير الـ Environment.

---

## مفاتيح الـ Context الشائعة

| المفتاح | الأثر |
|---|---|
| `lang` | لغة قراءة الـ Fields المترجمة، ولغة الرسائل |
| `tz` | المنطقة الزمنية |
| `active_test` | بقيمة `False` يُدرج البحث السجلات المؤرشفة |
| `default_<field>` | القيمة الافتراضية للـ Field عند الإنشاء |
| `search_default_<filter>` | ‏Filter مفعّل عند فتح الشاشة |
| `active_id` / `active_ids` / `active_model` | السجل أو السجلات التي نُفّذ منها Action، وتُستخدم في الـ Wizards (الفصل 20) |
| `allowed_company_ids` | الشركات المفعلة في الجلسة (الفصل 25) |

### `active_test`

يستبعد البحث افتراضيًا السجلات التي `active` فيها `False`. ولتضمينها:

```python
all_patients = self.env["hospital.patient"].with_context(active_test=False).search([])
```

وهو ما استخدمه Project 3 في Action التخصصات، ليعرض النشطة والمؤرشفة معًا.

### `default_*`

يؤثر المفتاح `default_<field>` في كل سجل يُنشأ بهذا الـ Context، ومنها السجلات التي تُنشأ داخليًا. فإذا مُرر `default_state` لإنشاء موعد، ثم أنشأ الكود في المسار نفسه سجلًا آخر له Field باسم `state`، يأخذ هذا السجل القيمة نفسها. ولهذا يُقصر تمرير هذه المفاتيح على الموضع الذي تحتاجه.

---

## تغيير الـ Environment

تُرجع كل الـ Methods التالية **Recordset جديدًا** بالسجلات نفسها في Environment معدل، ولا تغير الـ Recordset الأصلي:

| الـ Method | الأثر |
|---|---|
| `with_context(key=value)` | إضافة مفاتيح إلى الـ Context أو تعديلها |
| `with_context(dict)` | استبدال الـ Context بالكامل |
| `with_user(user)` | تنفيذ العمليات باسم مستخدم آخر وبصلاحياته |
| `with_company(company)` | جعل شركة أخرى هي الشركة الحالية |
| `sudo()` | تجاوز الصلاحيات |
| `sudo(False)` | العودة إلى خضوع الصلاحيات |

```python
# Read specialty names in Arabic
specialties = self.env["hospital.specialty"].search([])
arabic_names = specialties.with_context(lang="ar_001").mapped("name")
```

> [!NOTE]
> تُرجع القراءة بلغة `ar_001` الترجمة العربية فقط إذا كانت اللغة العربية مثبتة في الـ Database وكانت للـ Field ترجمة بها، وإلا تُرجع القيمة الأصلية.

---

## ‏sudo ومخاطره

تُنفذ الـ Method المسماة `sudo()` العمليات متجاوزةً كل قواعد الصلاحيات، مع إبقاء المستخدم الحالي في `env.user`. وتُستخدم عندما يحتاج منطق العمل إلى بيانات لا يملك المستخدم صلاحية رؤيتها، لكن الوصول إليها في هذا الموضع مبرر.

**مثال مشروع:** يحتاج موظف الاستقبال عند حجز موعد إلى التحقق من أن الطبيب ليس لديه موعد متعارض. وفي الفصل 25 لن يملك موظف الاستقبال صلاحية رؤية تفاصيل كل المواعيد، لكن التحقق من التعارض يتطلب البحث فيها جميعًا. فيُنفذ البحث بـ `sudo`، ولا يُعرض منه للمستخدم إلا النتيجة: هل يوجد تعارض أم لا.

```python
conflicts = self.env["hospital.appointment"].sudo().search_count([...])
```

**مخاطر `sudo`:**

- **كشف البيانات:** إذا أُرجعت نتيجة البحث بـ `sudo` إلى الواجهة، يرى المستخدم بيانات لا يحق له رؤيتها.
- **انتقال الأثر:** كل Recordset يُحصل عليه من Recordset بـ `sudo`، عبر علاقة أو بحث، يحمل `sudo` أيضًا. فقد يمتد تجاوز الصلاحيات إلى عمليات لم يُقصد بها.
- **الكتابة:** تعديل البيانات بـ `sudo` بناءً على مدخلات المستخدم قد يتيح له تعديل ما لا يحق له تعديله.

القاعدة العملية: يُطبَّق `sudo` على أضيق نطاق ممكن، أي على العملية التي تحتاجه فقط، ولا يُعاد الـ Recordset الناتج عنه إلى المستخدم، ولا تُبنى عليه عمليات كتابة تعتمد على مدخلات المستخدم دون تحقق. وسيعود الفصل 25 إلى المراجعة الأمنية للكود الذي يستخدم `sudo`.

---

## المنطقة الزمنية

ذكر الفصل 09 أن الـ `Datetime` يُخزَّن بتوقيت UTC، وتحوّله الواجهة إلى توقيت المستخدم. لكن الكود يعمل بتوقيت UTC، فيحتاج التحويل عندما يتعامل مع مفاهيم مرتبطة بالتوقيت المحلي، كحدود اليوم أو ساعات الدوام أو عرض الوقت في رسالة.

```python
from odoo import fields

local_start = fields.Datetime.context_timestamp(self, appointment.start)
```

تُرجع `context_timestamp` الوقت بالمنطقة الزمنية المحددة في الـ Context، أو في إعدادات المستخدم. وفي الاتجاه المعاكس، حين يُبنى وقت محلي ويُراد تخزينه، يُحوَّل إلى UTC قبل التخزين.

وقد عرض الفصل 14 حلًا أبسط لأكثر حالات البحث شيوعًا: القيم النسبية مثل `"today"` في الـ Domains، التي تُحسب بتوقيت المستخدم تلقائيًا. ويحتاج المطور إلى التحويل اليدوي في حالات أخرى، كالتحقق من أن موعدًا يقع ضمن ساعات الدوام المحلية.

---

## Direct SQL

يتيح `self.env.cr` تنفيذ SQL مباشرة على الـ Database. وهو متاح لحالات خاصة، كالتقارير التي تحتاج استعلامات لا يعبر عنها الـ ORM بكفاءة، أو ترحيل البيانات. لكن استخدامه يتجاوز طبقة الـ ORM كلها:

- **لا صلاحيات:** لا تُطبَّق الـ Access Records على SQL المباشر.
- **لا Cache:** يجهل الـ ORM التعديلات التي تمت بـ SQL، فقد يعمل على قيم قديمة محفوظة في الـ Cache.
- **لا منطق عمل:** لا تُنفَّذ الـ Constraints المكتوبة في Python، ولا تُعاد الحسابات، ولا يُسجَّل التعديل في الـ Chatter.

وإذا لزم استخدامه، يُبنى الاستعلام بالـ Class المسمى `SQL` من `odoo.tools`، الذي يمرر القيم معاملاتٍ منفصلة عن نص الاستعلام، فيمنع **SQL Injection**:

```python
from odoo.tools import SQL

self.env.cr.execute(SQL(
    "SELECT doctor_id, COUNT(*) FROM hospital_appointment WHERE state = %s GROUP BY doctor_id",
    "done",
))
rows = self.env.cr.fetchall()
```

> [!CAUTION]
> لا تُدمج قيم يتحكم فيها المستخدم في نص استعلام SQL بتنسيق النصوص، مثل `f"... WHERE name = '{name}'"`. فهذا يتيح للمستخدم تنفيذ SQL خاص به على الـ Database.

وفي معظم الحالات، يكفي `_read_group` الذي عرضه الفصل 13 للتجميع دون SQL مباشر، مع الحفاظ على الصلاحيات.

---

## تطبيق على المستشفى

### القيمة الافتراضية للطبيب

عندما يُنشئ طبيب موعدًا، يُفترض أن يكون الطبيب نفسه. وتُحدد القيمة الافتراضية بـ Function تقرأ المستخدم الحالي من الـ Environment:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
from odoo import api, fields, models


class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ...

    @api.model
    def _default_doctor_id(self):
        return self.env["hospital.doctor"].search([("user_id", "=", self.env.uid)], limit=1)

    doctor_id = fields.Many2one(
        "hospital.doctor", required=True, ondelete="restrict", index=True,
        default=_default_doctor_id,
    )
```

تُعرَّف الـ Function قبل الـ Field الذي يستخدمها، لأن Python يقرأ الـ Class من الأعلى إلى الأسفل.

### عرض الوقت المحلي

تُضاف إلى الـ Class نفسه Method تولّد وصفًا مقروءًا لوقت بداية الموعد، وستستخدمها الرسائل والتذكيرات في الفصول اللاحقة:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
    def _get_local_start_display(self):
        self.ensure_one()
        tz = self.patient_id.partner_id.tz or self.env.context.get("tz") or self.env.user.tz
        local_start = fields.Datetime.context_timestamp(self.with_context(tz=tz), self.start)
        return local_start.strftime("%Y-%m-%d %H:%M")
```

تختار الـ Method المنطقة الزمنية بالترتيب: منطقة المريض المحفوظة في الـ Contact الخاص به، ثم منطقة الـ Context، ثم منطقة المستخدم الحالي. ولا يكفي توقيت المستخدم وحده، لأن الرسالة تذهب إلى المريض، وقد يرسلها مستخدم آخر غير الموظف. فالتذكيرات مثلًا يرسلها Scheduled Action يعمل بالمستخدم `__system__` (الفصل 26)، ومنطقته الزمنية في الـ Demo Data هي `Europe/Brussels`، فيظهر الموعد للمريض بوقت خاطئ.

ويُمرَّر `tz` إلى `context_timestamp` بـ `with_context`، لأن `context_timestamp` تقرأ المنطقة الزمنية من الـ Context الخاص بالسجل الذي تستقبله.

### ‏Action لمواعيد الطبيب

يُضاف Action يفتح المواعيد مع تفعيل الـ Filters المسماة `filter_my` و`filter_open`، وهي التي عرّفها الفصل 14 في الـ Search View، فيعرض مواعيد الطبيب الحالي غير المنتهية:

**`custom-addons/hospital/views/hospital_appointment_views.xml`**

```xml
<record id="hospital_appointment_action_my" model="ir.actions.act_window">
    <field name="name">My Appointments</field>
    <field name="res_model">hospital.appointment</field>
    <field name="view_mode">list,form</field>
    <field name="context">{'search_default_filter_my': 1, 'search_default_filter_open': 1}</field>
</record>
```

ويُضاف إليه Menu ظاهر لمجموعة الأطباء فقط، بالخاصية `groups` التي عرضها الفصل 11:

**`custom-addons/hospital/views/hospital_menus.xml`**

```xml
<menuitem id="hospital_menu_appointment_my"
          name="My Appointments"
          parent="hospital_menu_root"
          action="hospital_appointment_action_my"
          sequence="6"
          groups="group_hospital_doctor"/>
```

ثم يُحدَّث الـ Module ليظهر الـ Menu للمستخدمين في مجموعة الأطباء.

---

## Summary

- يحمل كل Recordset Environment يحدد المستخدم والشركة والـ Context ومؤشر تجاوز الصلاحيات.
- ‏`env.user` و`env.company` و`env.lang` و`env.tz` و`env.ref` من أكثر ما يُستخدم في الكود.
- الـ Context `dict` للقراءة فقط، ومن مفاتيحه `lang` و`active_test` و`default_*` و`active_ids`.
- ‏`with_context` و`with_user` و`with_company` و`sudo` تُرجع Recordsets جديدة دون تعديل الأصلي.
- ‏`sudo` يتجاوز الصلاحيات، ويُقصر على أضيق نطاق، ولا تُعاد نتائجه إلى المستخدم.
- تُحوَّل قيم الـ Datetime إلى توقيت المستخدم بـ `context_timestamp`.
- ‏SQL المباشر يتجاوز الصلاحيات والـ Cache ومنطق العمل، ويُبنى بالـ Class المسمى `SQL` لمنع الحقن.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Environment | كائن يحمل الـ Cursor والمستخدم والـ Context ومؤشر الصلاحيات |
| Context | ‏`dict` يحمل قيمًا تؤثر في سلوك العمليات |
| Cursor | الاتصال بالـ Database الذي تُنفَّذ عبره الاستعلامات |
| `sudo` | تنفيذ العمليات متجاوزة الصلاحيات |
| `with_context` | إنشاء Recordset بـ Context معدل |
| `active_test` | مفتاح Context يحدد استبعاد السجلات المؤرشفة من البحث |
| `env.ref` | الوصول إلى سجل بالـ External ID الخاص به |
| `context_timestamp` | تحويل Datetime من UTC إلى توقيت المستخدم |
| SQL Injection | ثغرة تنتج عن دمج مدخلات المستخدم في نص استعلام SQL |

---

## Review Questions

**1.** ينفذ مطور `self.env["hospital.patient"].search([])` داخل Method يستدعيها زر في الواجهة. باسم أي مستخدم يُنفَّذ البحث، وما الذي يحدد نتائجه؟

> [!success]- الإجابة
> باسم المستخدم الذي ضغط الزر، لأن الـ Recordset الجديد يرث Environment الـ Recordset الذي استُدعيت عليه الـ Method. وتحدد صلاحيات هذا المستخدم السجلات التي يُرجعها البحث، وتستبعد المؤرشفة ما لم يُغيَّر `active_test`.

**2.** ما الخطأ في السطر التالي؟ وما الصيغة الصحيحة؟

```python
self.env.context["active_test"] = False
```

> [!success]- الإجابة
> الـ Context للقراءة فقط ولا يُعدَّل مباشرة. الصحيح إنشاء Recordset بـ Context معدل:
>
> ```python
> records = self.with_context(active_test=False)
> ```

**3.** يعرض Controller قائمة الأطباء المتاحين للمرضى في بوابة الموقع، ويبحث فيها بـ `sudo()` ثم يُرجع الـ Recordset كما هو إلى القالب. ما الخطر في ذلك؟

> [!success]- الإجابة
> الـ Recordset الناتج يحمل `sudo`، فأي Field أو علاقة يقرؤها القالب منه تُقرأ متجاوزة الصلاحيات. فقد يعرض القالب، عن غير قصد، بيانات مثل المواعيد أو بيانات حساب الطبيب. الأسلم أن يُقرأ منه ما يلزم فقط، أو أن يُقيَّد بـ Fields محددة قبل إرساله.

**4.** يُخزَّن موعد بقيمة `2026-12-01 21:30:00` بتوقيت UTC، والمستخدم في منطقة زمنية متقدمة بثلاث ساعات. في أي يوم يقع الموعد بالنسبة للمستخدم؟ ولماذا يهم ذلك عند البحث عن مواعيد يوم محدد؟

> [!success]- الإجابة
> يقع في `2026-12-02` الساعة `00:30` بتوقيت المستخدم. فإذا حُسبت حدود اليوم بتوقيت UTC، سيظهر الموعد في مواعيد الأول من ديسمبر بدل الثاني. ولذلك تُحسب حدود اليوم بتوقيت المستخدم، كما تفعل القيم النسبية في الـ Domains.

**5.** ما الخطر في الاستعلام التالي، وكيف يُكتب بأمان؟

```python
self.env.cr.execute(f"SELECT id FROM hospital_patient WHERE national_id = '{national_id}'")
```

> [!success]- الإجابة
> القيمة تُدمج في نص الاستعلام، فإذا تحكم المستخدم فيها يستطيع إدخال SQL خاص به. والصيغة الآمنة تمرر القيمة معاملًا منفصلًا:
>
> ```python
> self.env.cr.execute(SQL("SELECT id FROM hospital_patient WHERE national_id = %s", national_id))
> ```
>
> والأفضل في هذه الحالة استخدام `search`، فهو يطبق الصلاحيات أيضًا.

**6.** لماذا تُعرَّف الـ Function المسماة `_default_doctor_id` قبل الـ Field المسمى `doctor_id` في الـ Class؟

> [!success]- الإجابة
> لأن الـ Field يشير إلى الـ Function نفسها بالقيمة `default=_default_doctor_id`، وPython يقرأ جسم الـ Class بالترتيب، فيجب أن تكون الـ Function معرّفة قبل السطر الذي يستخدمها.

---

## Sources

- [Odoo 20 — ORM API: Environment](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Odoo 20 — Security in Odoo: Unsafe Public Methods and SQL Injections](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)
- [Odoo 20 — `odoo/orm/environments.py`](https://github.com/odoo/odoo/blob/20.0/odoo/orm/environments.py)
- [Odoo 20 — ORM Changelog](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm/changelog.html)

---

**Previous:** [14 Domains](14%20Domains.md) · [Syllabus](../SYLLABUS.md) · **Next:** [16 Computed and Related Fields](16%20Computed%20and%20Related%20Fields.md)
