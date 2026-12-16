---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 8
kind: chapter
status: complete
---
# 30 Testing

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#لماذا الـ Tests الآلية|لماذا الـ Tests الآلية]]
- [[#بنية الـ Tests في الـ Module|بنية الـ Tests في الـ Module]]
- [[#TransactionCase|TransactionCase]]
- [[#Test Data|Test Data]]
- [[#Assertions|Assertions]]
- [[#اختبار الـ Permissions|اختبار الـ Permissions]]
- [[#Form|Form]]
- ‏[[#‏Tags وتشغيل الـ Tests|Tags وتشغيل الـ Tests]]
- ‏[[#‏HttpCase وTours|HttpCase وTours]]
- [[#JavaScript Tests|JavaScript Tests]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

تحقق Project 4 من قواعد المواعيد بـ Script يُنفذ يدويًا في الـ Odoo Shell، وأشار إلى أن الفصل 30 سيعرض الطريقة المعتمدة. فالـ Script اليدوي لا يُنفذ إلا إذا تذكره المطور، ولا يكشف أن تعديلًا جديدًا كسر قاعدة قديمة.

يعرض هذا الفصل الـ Testing Framework في Odoo، المبني على `unittest` في Python: كتابة الـ Tests داخل الـ Module، وتنظيم بياناتها، واختبار الـ Permissions وسلوك الـ Forms، وتشغيل الـ Tests مع كل تثبيت أو تحديث. ويعرض باختصار Tests الواجهة بالـ Tours وTests JavaScript.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يكتب Python Tests لـ Module بـ `TransactionCase`.
2. يُنشئ بيانات الـ Test مرة واحدة لكل Class بـ `setUpClass`.
3. يختبر الـ Constraints والـ Permissions وقواعد الانتقال، بما فيها الحالات التي يُتوقع فيها خطأ.
4. يحاكي سلوك الـ Form بـ `Form`، فيختبر الـ Onchange والـ Computed Fields كما يراها المستخدم.
5. يشغل الـ Tests من الـ Command Line ويختار منها بالـ Tags.

---

## لماذا الـ Tests الآلية

| ما تضمنه الـ Tests | المثال في المستشفى |
|---|---|
| أن القواعد تعمل الآن | Constraint التعارض يرفض الموعد المتداخل |
| أن القواعد ما زالت تعمل بعد كل تعديل | إضافة `buffer` بين المواعيد لا تكسر قبول المواعيد الملاصقة |
| أن الـ Upgrade إلى إصدار Odoo جديد لم تكسر شيئًا | تغير في الـ ORM لا يغير سلوك `_read_group` الذي يعتمد عليه الكود |
| توثيقًا قابلًا للتنفيذ لما يُفترض أن يفعله الكود | Test يوضح أن الطبيب لا يرى إلا مواعيده |

ويُسمى الخطأ الذي يمنعه الصف الثاني **Regression**: عودة خطأ سبق إصلاحه، أو تعطل سلوك كان يعمل، بسبب تعديل لاحق.

وقد ذكر الفصل 02 أن Odoo.sh يشغّل الـ Tests تلقائيًا مع كل Commit، وهذا ما يجعل الـ Tests شرطًا عمليًا في المشاريع التي يعمل عليها فريق.

---

## بنية الـ Tests في الـ Module

```text
hospital/
└── tests/
    ├── __init__.py
    ├── common.py                 ← Shared test data
    ├── test_appointment.py
    └── test_access.py
```

**`custom-addons/hospital/tests/__init__.py`**

```python
from . import test_appointment
from . import test_access
```

يكتشف Odoo الـ Tests في المجلد `tests` تلقائيًا، فلا يُستورد من `hospital/__init__.py`. ويُكتب كل Test Method تبدأ بـ `test_` في Class يرث من أحد Classes الـ Test في `odoo.tests`.

---

## TransactionCase

الـ Class الأساسي لـ Tests الـ Models هو **`TransactionCase`**:

```python
from odoo.tests import TransactionCase


class TestAppointment(TransactionCase):

    def test_reference_is_generated(self):
        appointment = self.env["hospital.appointment"].create({...})
        self.assertTrue(appointment.name.startswith("APT/"))
```

| الـ Attribute | الأثر |
|---|---|
| `self.env` | ‏Environment بالـ Superuser، كما في الـ Odoo Shell |
| ‏Transaction لكل Class | تُنشأ بيانات `setUpClass` مرة واحدة، وتُلغى في نهاية الـ Class |
| ‏Savepoint لكل Test | ما يغيره كل Test يُلغى بعده، فلا يؤثر في الـ Test التالي |

وبهذا لا يترك أي Test أثرًا في الـ Database، ولا تعتمد الـ Tests على ترتيب تنفيذها.

> [!CAUTION]
> لا تُستدعى `self.env.cr.commit()` في الـ Tests أبدًا. فهي تحفظ بيانات الـ Test في الـ Database فعليًا، وتكسر العزل بين الـ Tests.

---

## Test Data

تُنشأ البيانات المشتركة بين Tests الـ Class في `setUpClass`، مرة واحدة، بدل إنشائها في كل Test:

```python
class TestAppointment(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.doctor = cls.env["hospital.doctor"].create({"name": "Test Doctor", "appointment_duration": 0.5})
        cls.patient = cls.env["hospital.patient"].create({"name": "Test Patient"})
```

ويُفضَّل ألا تعتمد الـ Tests على الـ Demo Data، كما ذكر الفصل 08. فالـ Demo Data قد لا تكون محمّلة، وقد تتغير، فيفشل الـ Test لسبب لا علاقة له بالكود. وكل Test يُنشئ البيانات التي يحتاجها بالقيم التي يتحقق منها.

### `common.py`

حين تشترك عدة ملفات Test في البيانات نفسها، تُجمع في Class أساسي في `common.py`، ترث منه Classes الـ Test. ويُوضع فيه أيضًا الـ Helper Method المسمى `_create_appointment` الذي تستخدمه Tests هذا الفصل لإنشاء موعد بأقل قدر من القيم:

**`custom-addons/hospital/tests/common.py`**

```python
from odoo.tests import TransactionCase, new_test_user


class HospitalTestCommon(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.receptionist = new_test_user(cls.env, login="test_reception",
                                         groups="hospital.group_hospital_receptionist")
        cls.doctor_user = new_test_user(cls.env, login="test_doctor",
                                        groups="hospital.group_hospital_doctor")
        cls.doctor = cls.env["hospital.doctor"].create({"name": "Dr. Test", "user_id": cls.doctor_user.id})
        cls.other_doctor = cls.env["hospital.doctor"].create({"name": "Dr. Other"})
        cls.patient = cls.env["hospital.patient"].create({"name": "Test Patient", "national_id": "T-001"})

    def _create_appointment(self, start, doctor=None):
        return self.env["hospital.appointment"].create({
            "patient_id": self.patient.id,
            "doctor_id": (doctor or self.doctor).id,
            "start": start,
        })
```

تُنشئ `new_test_user` مستخدمًا للاختبار بالـ Groups المحددة بالـ External IDs، مفصولة بفاصلة.

---

## Assertions

يرث `TransactionCase` كل الـ Assertions من `unittest`، ومنها:

| الـ Assertion | يتحقق من |
|---|---|
| `assertEqual(a, b)` | تساوي قيمتين |
| `assertTrue(x)` / `assertFalse(x)` | صحة شرط أو خطئه |
| `assertIn(a, b)` / `assertNotIn(a, b)` | وجود Element في مجموعة، ومنها الـ Recordsets |
| `assertRaises(Exception)` | رفع Exception داخل الـ Block |
| `assertRecordValues(records, [...])` | قيم عدة Fields في عدة Records، من Odoo |

### الأخطاء المتوقعة

القواعد تُختبر في حالتي النجاح والرفض. والرفض يُختبر بـ `assertRaises`:

```python
from odoo.exceptions import UserError, ValidationError

def test_overlap_is_rejected(self):
    self._create_appointment(datetime(2030, 1, 1, 9, 0))
    with self.assertRaises(ValidationError):
        self._create_appointment(datetime(2030, 1, 1, 9, 15))
```

وتُختبر الـ SQL Constraints بالـ Exception الذي ترفعه PostgreSQL، مع إخفاء رسالة الخطأ المتوقعة من الـ Logs بـ `mute_logger`، كما تفعل Tests `base` نفسها:

```python
from psycopg2 import IntegrityError

from odoo.tools import mute_logger

def test_national_id_is_unique(self):
    with self.assertRaises(IntegrityError), mute_logger("odoo.sql_db"):
        self.env["hospital.patient"].create({"name": "Duplicate", "national_id": "T-001"})
```

---

## اختبار الـ Permissions

يعمل `self.env` بـ Permissions الـ Superuser، فلا يكشف أي خطأ في الـ Permissions. ولاختبار ما يراه مستخدم معين، يُستخدم `with_user`:

```python
from odoo.exceptions import AccessError

def test_doctor_sees_only_own_appointments(self):
    own = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.doctor)
    other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)

    Appointment = self.env["hospital.appointment"].with_user(self.doctor_user)
    visible = Appointment.search([])
    self.assertIn(own, visible)
    self.assertNotIn(other, visible)

    with self.assertRaises(AccessError):
        other.with_user(self.doctor_user).read(["name"])
```

ويختبر هذا الـ Test أحد بنود جدول التحقق الذي نفذه Project 6 يدويًا، فيصبح فحصًا يُنفذ مع كل تحديث.

---

## Form

يحاكي الـ Class المسمى `Form` من `odoo.tests` إدخال المستخدم في الـ Form View: يطبق القيم الافتراضية، وينفذ الـ Onchange، ويحسب الـ Computed Fields عند تعيين كل Field، كما يحدث في المتصفح:

```python
from odoo.tests import Form

def test_duration_follows_doctor(self):
    self.doctor.appointment_duration = 0.25
    with Form(self.env["hospital.appointment"]) as form:
        form.patient_id = self.patient
        form.doctor_id = self.doctor
        self.assertEqual(form.duration, 0.25)
        form.start = datetime(2030, 1, 1, 9, 0)
    appointment = form.save()
    self.assertEqual(appointment.end, datetime(2030, 1, 1, 9, 15))
```

ويستخدم `Form` تعريف الـ Form View الفعلي، فيكشف أيضًا Required Field غير معروض في الـ View، أو Field للقراءة فقط يحاول الـ Test تعديله.

---

## ‏Tags وتشغيل الـ Tests

### التشغيل

تُشغَّل الـ Tests عند تثبيت الـ Module أو تحديثه، بالخيار `--test-enable`:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_test \
    -i hospital --test-enable --stop-after-init
```

يُفضَّل تشغيلها على Database مخصصة للاختبار، تُنشأ وتُحذف عند الحاجة، لا على Database التطوير.

> [!WARNING]
> يشغّل `--test-enable` Tests **كل** Module يُثبَّت في الأمر نفسه، لا Tests `hospital` وحده. فعلى Database جديدة يثبّت الأمر `mail` و`phone_validation` وغيرهما من الـ Dependencies، ويشغّل آلاف الـ Tests الخاصة بها. وقد يفشل بعضها لأسباب لا علاقة لها بالكود، كـ Python Library اختيارية غير مثبتة. لذلك يُحصر التشغيل عادةً في الـ Module المطلوب بـ `--test-tags`، كما في القسم التالي.

ويُختار من الـ Tests بالخيار `--test-tags`، وصيغته `[-][tag][/module][:class][.method]`:

| القيمة | ما يُشغَّل |
|---|---|
| `/hospital` | كل Tests الـ Module المسمى `hospital` |
| `/hospital:TestAppointment` | ‏Class واحد |
| `/hospital:TestAppointment.test_overlap_is_rejected` | Test واحد |
| `hospital_access` | الـ Tests التي تحمل هذا الـ Tag |

ويغني `--test-tags` عن `--test-enable`، فهو يفعّل الـ Tests تلقائيًا.

### `@tagged`

| الـ Tag | المعنى |
|---|---|
| `post_install` | يُنفذ الـ Test بعد تثبيت كل الـ Modules، وهو الافتراضي في Odoo 20 |
| `at_install` | يُنفذ فور تثبيت الـ Module، قبل تثبيت ما بعده |
| `standard` | يُنفذ عند تشغيل الـ Tests دون تحديد Tags، وهو افتراضي |
| `-tag` | إزالة Tag، مثل `-standard` لـ Test طويل لا يُنفذ إلا عند طلبه |

```python
from odoo.tests import TransactionCase, tagged


@tagged("hospital_access")
class TestAccess(TransactionCase):
    ...
```

والـ Test بعد التثبيت هو الأقرب إلى الاستخدام الفعلي، لأن كل الـ Modules التي قد تؤثر في السلوك تكون مثبتة. ولهذا أصبح الافتراضي.

---

## ‏HttpCase وTours

يرث **`HttpCase`** من `TransactionCase`، ويضيف Server يعمل أثناء الـ Test، فيمكن إرسال Requests HTTP إليه بـ `url_open` بعد تسجيل الدخول بـ `authenticate`، كما في Test البوابة التالي، الذي يُكتب في `tests/` داخل الـ Module المسمى `hospital_portal` الذي بناه Project 7:

```python
from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestPortal(HttpCase):

    def test_portal_lists_own_appointments(self):
        self.authenticate("portal_patient", "portal_patient")
        response = self.url_open("/my/appointments")
        self.assertEqual(response.status_code, 200)
```

ويفترض المثال وجود مستخدم Portal بالـ Login وكلمة المرور `portal_patient`، مرتبط بمريض. فيُنشئه الـ Class في `setUpClass` بـ `create` على `res.users`، مع `password` والـ Group المسمى `base.group_portal`، كما تُنشأ بيانات أي Test آخر.

ويُستخدم أيضًا لتشغيل **Tours**: سيناريوهات بخطوات يُنفذها المتصفح على الواجهة، كفتح تطبيق والضغط على أزرار وإدخال قيم، وتُكتب بـ JavaScript. وهي أبطأ من Python Tests بكثير، وتتأثر بتغيرات الواجهة، فتُقصر على الـ Paths الحرجة. ويُشغَّل الـ Tour بـ `self.start_tour(...)`، أو يُنفَّذ كود JavaScript في صفحة بـ `self.browser_js(...)`.

> [!WARNING]
> تحتاج الـ Tours و`browser_js` إلى متصفح Chrome أو Chromium مثبت على الجهاز، وإلى Python Library المسماة `websocket-client`. فإذا نقص أحدهما **تُتخطى الـ Tests دون أن تفشل**، ويظهر في الـ Log سطر `skipped ... websocket-client module is not installed` أو ما يشبهه، وتنتهي النتيجة بـ `0 failed`. لذلك تُراجع الـ Logs للتأكد من أن Tests المتصفح نُفذت فعلًا. أما `url_open` فلا يحتاج إلى متصفح.

---

## JavaScript Tests

تُكتب Tests الـ Components التي يعرضها الفصل 29 بإطار **HOOT** الخاص بـ Odoo، في ملفات `*.test.js` داخل `static/tests/`، وتُضاف إلى الـ Bundle المسمى `web.assets_unit_tests`. وتختبر الـ Component معزولًا مع Server وهمي، فلا تحتاج إلى Database. ويحيل الفصل إلى التوثيق الرسمي في Sources لتفاصيلها.

---

## تطبيق على المستشفى

**`custom-addons/hospital/tests/test_appointment.py`**

```python
from datetime import datetime

from psycopg2 import IntegrityError

from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged
from odoo.tools import mute_logger

from .common import HospitalTestCommon


@tagged("hospital")
class TestAppointment(HospitalTestCommon):

    def test_reference_is_generated(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        self.assertTrue(appointment.name.startswith("APT/"))

    def test_overlap_is_rejected(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        with self.assertRaises(ValidationError):
            self._create_appointment(datetime(2030, 1, 1, 9, 15))

    def test_adjacent_is_allowed(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        adjacent = self._create_appointment(datetime(2030, 1, 1, 9, 30))
        self.assertTrue(adjacent)

    def test_other_doctor_same_time_is_allowed(self):
        self._create_appointment(datetime(2030, 1, 1, 9, 0))
        other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)
        self.assertTrue(other)

    def test_cancelled_does_not_block(self):
        first = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        first.action_cancel()
        second = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        with self.assertRaises(ValidationError):
            first.action_draft()
        self.assertEqual(second.state, "draft")

    def test_workflow(self):
        appointment = self._create_appointment(datetime(2030, 1, 1, 9, 0))
        appointment.action_confirm()
        appointment.action_done()
        self.assertEqual(appointment.state, "done")
        with self.assertRaises(UserError):
            appointment.action_confirm()
        with self.assertRaises(UserError):
            appointment.unlink()

    def test_duration_follows_doctor(self):
        self.doctor.appointment_duration = 0.25
        with Form(self.env["hospital.appointment"]) as form:
            form.patient_id = self.patient
            form.doctor_id = self.doctor
            self.assertEqual(form.duration, 0.25)
            form.start = datetime(2030, 1, 1, 9, 0)
        appointment = form.save()
        self.assertEqual(appointment.end, datetime(2030, 1, 1, 9, 15))

    def test_national_id_is_unique(self):
        with self.assertRaises(IntegrityError), mute_logger("odoo.sql_db"):
            self.env["hospital.patient"].create({"name": "Duplicate", "national_id": "T-001"})
```

تُستخدم في الـ Tests تواريخ بعيدة في المستقبل، كعام 2030، فلا تتأثر بتاريخ تشغيلها، ولا بالـ Crons التي تلغي المسودات الفائتة.

ويُبنى `test_access.py` بالنمط نفسه على اختبار الـ Permissions الذي عرضه القسم الخاص به، ويُضاف إليه Test لكل بند من جدول التحقق في Project 6:

**`custom-addons/hospital/tests/test_access.py`**

```python
from datetime import datetime

from odoo.exceptions import AccessError
from odoo.tests import tagged

from .common import HospitalTestCommon


@tagged("hospital", "hospital_access")
class TestAccess(HospitalTestCommon):

    def test_doctor_sees_only_own_appointments(self):
        own = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.doctor)
        other = self._create_appointment(datetime(2030, 1, 1, 9, 0), doctor=self.other_doctor)

        visible = self.env["hospital.appointment"].with_user(self.doctor_user).search([])
        self.assertIn(own, visible)
        self.assertNotIn(other, visible)
        with self.assertRaises(AccessError):
            other.with_user(self.doctor_user).read(["name"])

    def test_doctor_cannot_create_patient(self):
        with self.assertRaises(AccessError):
            self.env["hospital.patient"].with_user(self.doctor_user).create({"name": "X"})

    def test_receptionist_cannot_delete_patient(self):
        with self.assertRaises(AccessError):
            self.patient.with_user(self.receptionist).unlink()
```

تُشغَّل الـ Tests:

```bash
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_test \
    -i hospital --test-tags /hospital --stop-after-init
```

وتلخص الـ Logs في النهاية عدد الـ Tests ونتيجتها، وتعرض لكل Test فاشل اسمه والـ Traceback الخاص به.

---

## Summary

- تضمن الـ Tests الآلية أن القواعد تعمل، وأنها ما زالت تعمل بعد كل تعديل وكل Upgrade.
- تُكتب في `tests/` داخل الـ Module، ويكتشفها Odoo تلقائيًا.
- ‏`TransactionCase` يعزل كل Test بـ Savepoint، وتُلغى بياناته بعده.
- تُنشأ البيانات المشتركة في `setUpClass`، ولا تعتمد الـ Tests على الـ Demo Data.
- تُختبر القواعد في حالتي القبول والرفض، والرفض بـ `assertRaises`.
- تُختبر الـ Permissions بـ `with_user`، لأن `self.env` يعمل بالـ Superuser.
- ‏`Form` يحاكي الـ Form View بقيمها الافتراضية والـ Onchange والـ Computed Fields.
- تُشغَّل الـ Tests بـ `--test-enable` أو `--test-tags`، والافتراضي في Odoo 20 تنفيذها بعد تثبيت كل الـ Modules.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Automated Test | كود يتحقق من سلوك كود آخر ويُنفذ آليًا |
| `TransactionCase` | ‏Class لـ Tests الـ Models، يعزل كل Test في Savepoint |
| `setUpClass` | ‏Method تُنشئ البيانات المشتركة لـ Tests الـ Class مرة واحدة |
| Assertion | فحص في الـ Test يفشل إذا لم يتحقق |
| `Form` | أداة تحاكي إدخال المستخدم في الـ Form View |
| Test Tag | Tag يُستخدم لاختيار الـ Tests عند التشغيل |
| `post_install` | تنفيذ الـ Test بعد تثبيت كل الـ Modules |
| `HttpCase` | ‏Class لـ Tests HTTP والمتصفح |
| Tour | سيناريو خطوات على الواجهة ينفذه متصفح آلي |
| HOOT | الـ Framework الخاص بـ Odoo لـ JavaScript Tests |
| Regression | عودة خطأ سبق إصلاحه بسبب تعديل لاحق |

---

## Review Questions

**1.** لماذا لا تعتمد الـ Tests على مريض معرّف في الـ Demo Data؟

> [!success]- الإجابة
> لأن الـ Demo Data قد لا تكون محمّلة في Database الـ Test، وقد تُعدَّل قيمها لاحقًا، فيفشل الـ Test لسبب لا يتعلق بالكود. ينشئ الـ Test بياناته بنفسه بالقيم التي يتحقق منها.

**2.** نجح Test يتحقق من أن الطبيب لا يحذف المواعيد، مع أن الـ Permissions تسمح له بالحذف خطأً. ما الخلل المحتمل في الـ Test؟

> [!success]- الإجابة
> أن الـ Test ينفذ الحذف بـ `self.env` الذي يعمل بالـ Superuser، فلا تُطبق الـ Permissions أصلًا، أو أنه يتحقق من شيء آخر. يجب تنفيذ العملية بـ `with_user(self.doctor_user)` والتحقق من `AccessError`.

**3.** ما الفرق في ما يكشفه الـ Tests الاثنان: إنشاء موعد بـ `create` مباشرة، وإنشاؤه بـ `Form`؟

> [!success]- الإجابة
> ‏`create` يختبر منطق الـ Model وحده. أما `Form` فيحاكي الواجهة: يطبق القيم الافتراضية والـ Onchange، ويستخدم تعريف الـ Form View الفعلي، فيكشف أيضًا مشكلات الواجهة، كـ Required Field غير معروض أو تنبيه Onchange.

**4.** لماذا يُستخدم عام 2030 في تواريخ Tests المواعيد؟

> [!success]- الإجابة
> ليكون الموعد في المستقبل دائمًا مهما كان تاريخ تشغيل الـ Test، فلا تتأثر النتائج بقواعد تعتمد على الوقت الحالي، كإلغاء المسودات الفائتة أو منع الحجز في الماضي.

**5.** اكتب أمرًا يشغّل الـ Test `test_overlap_is_rejected` وحده.

> [!success]- الإجابة
> ```bash
> .venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_test \
>     -u hospital --test-tags /hospital:TestAppointment.test_overlap_is_rejected --stop-after-init
> ```

**6.** ما خطورة استدعاء `self.env.cr.commit()` داخل Test؟

> [!success]- الإجابة
> يحفظ بيانات الـ Test في الـ Database فعليًا، فلا تُلغى بعده. فتؤثر في الـ Tests التالية، وتبقى في Database الـ Test، وقد تجعل الـ Tests تنجح أو تفشل بحسب ترتيب تنفيذها.

---

## Sources

- [Odoo 20 — Testing Odoo](https://www.odoo.com/documentation/20.0/developer/reference/backend/testing.html)
- [Odoo 20 — Safeguard Your Code with Unit Tests (Tutorial)](https://www.odoo.com/documentation/20.0/developer/tutorials/unit_tests.html)
- [Odoo 20 — JavaScript Unit Testing (HOOT)](https://www.odoo.com/documentation/20.0/developer/reference/frontend/unit_testing.html)
- [Odoo 20 — `odoo/tests/common.py`](https://github.com/odoo/odoo/blob/20.0/odoo/tests/common.py)
- [Python — unittest](https://docs.python.org/3/library/unittest.html)

---

**Previous:** [Project 7 - Patient Portal and Dashboard](../07%20-%20Web%20Layer%20and%20Frontend/Project%207%20-%20Patient%20Portal%20and%20Dashboard.md) · [Syllabus](../SYLLABUS.md) · **Next:** [31 Debugging and Performance](31%20Debugging%20and%20Performance.md)
