---
type: learning
course: odoo-20-development
odoo_version: "20.0"
unit: 8
kind: chapter
status: complete
---
# 31 Debugging and Performance

## Table of Contents

- [[#Introduction|Introduction]]
- [[#Learning Objectives|Learning Objectives]]
- [[#منهجية التشخيص|منهجية التشخيص]]
- ‏[[#‏Logging في الكود|Logging في الكود]]
- [[#التحكم في الـ Logs|التحكم في الـ Logs]]
- [[#تشخيص أخطاء الـ Permissions|تشخيص أخطاء الـ Permissions]]
- [[#الأداء في Odoo|الأداء في Odoo]]
- [[#Profiling|Profiling]]
- [[#أنماط الأداء|أنماط الأداء]]
- [[#Indexes|Indexes]]
- [[#بيانات بحجم Production|بيانات بحجم Production]]
- [[#تطبيق على المستشفى|تطبيق على المستشفى]]
- [[#Summary|Summary]]
- [[#Key Terms|Key Terms]]
- [[#Review Questions|Review Questions]]
- [[#Sources|Sources]]

---

## Introduction

عرض الفصل 06 أدوات التشخيص في الـ Development Environment: الـ Debugger، والـ Developer Mode، والـ Odoo Shell. لكن كثيرًا من المشكلات لا تظهر في الـ Development Environment: خطأ لا يحدث إلا مع بيانات مستخدم معين، أو شاشة تفتح في ثانية مع مئة موعد، وفي عشرين ثانية مع مئة ألف.

يعرض هذا الفصل التشخيص حين لا يتاح الـ Debugger، اعتمادًا على الـ Logs، ثم ينتقل إلى الأداء: كيف يُقاس، وأين تكمن الأسباب الشائعة لبطئه في Odoo، وكيف تُعالج. ويختم بأداة يوفرها Odoo 20 لتوليد بيانات بحجم Production لاختبار الأداء قبل الـ Deployment.

---

## Learning Objectives

بعد دراسة هذا الفصل يكون الطالب قادرًا على أن:

1. يتبع منهجية منظمة لتشخيص خطأ من وصف المستخدم إلى السبب.
2. يضيف Logging إلى الكود بمستويات مناسبة، ويتحكم في الـ Logs بحسب الـ Logger.
3. يقيس أداء عملية بالـ Profiler، ويحدد مصدر البطء منه.
4. يعالج الأنماط الشائعة للبطء في كود Odoo.
5. يولد بيانات تجريبية بحجم كبير لاختبار الأداء.

---

## منهجية التشخيص

1. **إعادة إنتاج الخطأ:** بالمستخدم نفسه، أو بمستخدم بالـ Groups نفسها، وبالبيانات نفسها. فكثير من الأخطاء ترتبط بـ Permissions المستخدم أو بحالة Record معين.
2. **قراءة الـ Logs:** في وقت الخطأ، بدءًا من أسطر `ERROR` و`WARNING`، وقراءة الـ Traceback من الأسفل كما شرح الفصل 05.
3. **تحديد الطبقة:** هل الخطأ في الواجهة، فيظهر في Console المتصفح، أم في الـ Server، فيظهر في الـ Logs؟ وهل هو في الكود المخصص أم في Module قياسي؟
4. **عزل السبب:** بـ Test يعيد إنتاج الخطأ، كما عرض الفصل 30، أو بالـ Odoo Shell.
5. **الإصلاح والتحقق:** ويبقى الـ Test الذي أعاد إنتاج الخطأ جزءًا من الـ Tests، فيمنع عودته.

---

## ‏Logging في الكود

يستخدم كل ملف Python في Odoo الـ Module القياسي `logging`، بـ Logger يحمل اسم الملف:

```python
import logging

_logger = logging.getLogger(__name__)
```

ويصبح اسم الـ Logger Path الملف، مثل `odoo.addons.hospital.models.hospital_appointment`، وهو ما يظهر في كل سطر Log كما وصفه الفصل 05.

| المستوى | الاستخدام في الكود |
|---|---|
| `_logger.debug` | تفاصيل لا تُعرض إلا عند التشخيص |
| `_logger.info` | Events عادية مهمة، كانتهاء Cron بعدد ما عالجه |
| `_logger.warning` | وضع غير متوقع لم يوقف العمل، كمريض دون بريد في تذكير |
| `_logger.error` | فشل عملية، ويُستخدم عادة مع الـ Exceptions التي تُعالج ولا تُرفع |
| `_logger.exception` | مثل `error`، ويضيف الـ Traceback تلقائيًا |

```python
_logger.info("Sent %d appointment reminders, %d remaining", len(appointments), remaining)
```

وتُمرر القيم Parameters منفصلة بالصيغة `%s` و`%d`، لا بـ f-string. فبهذا لا يُبنى النص إلا إذا كان المستوى مفعّلًا، ويُخزّن النص الثابت للرسالة منفصلًا عن قيمها، فيسهل البحث عنه وتجميعه في أدوات مراقبة الـ Logs.

> [!WARNING]
> لا تُكتب في الـ Logs بيانات حساسة: كلمات المرور، والـ API Keys، والبيانات الطبية للمرضى. فالـ Logs تُخزن في ملفات، ويصل إليها من يدير الـ Server، وتُنقل أحيانًا إلى أنظمة مراقبة خارجية.

---

## التحكم في الـ Logs

يحدد الخيار `--log-handler` مستوى كل Logger منفصلًا، فيمكن رفع تفاصيل جزء واحد من النظام دون إغراق الـ Logs:

```bash
--log-handler=odoo.addons.hospital:DEBUG
```

| الخيار | الأثر |
|---|---|
| `--log-level=debug` | كل الـ Loggers بمستوى `DEBUG` |
| `--log-handler=LOGGER:LEVEL` | مستوى Logger محدد، ويمكن تكراره |
| `--log-sql` | اختصار لـ `--log-handler=odoo.sql_db:DEBUG`: تسجيل كل SQL Queries |
| `--log-web` | اختصار لـ `--log-handler=odoo.http:DEBUG`: تسجيل Requests HTTP |
| `--logfile=PATH` | كتابة الـ Logs في ملف بدل الـ Terminal |

ويفيد `--log-sql` في رؤية الـ Queries التي يولدها الـ ORM لعملية معينة، وهو من أسرع الطرق لاكتشاف مشكلة N+1.

---

## تشخيص أخطاء الـ Permissions

عندما يرى المستخدم رسالة رفض Permission، تبين الرسالة الـ Groups التي تملك الـ Permission، كما عرض الفصل 10. لكن معرفة الموضع الذي طُلبت فيه القراءة الممنوعة قد يحتاج أكثر من ذلك، لأن الرفض قد يحدث في Computed Field أو علاقة لم يقصد الكود قراءتها.

ويفيد هنا الخيار `--dev=access` الذي عرضه الفصل 05: يسجل الـ Traceback الكامل لكل `AccessError` في الـ Logs، فيظهر السطر في الكود الذي طلب الوصول.

---

## الأداء في Odoo

يقضي Request نموذجي في Odoo وقته في ثلاثة مواضع:

| الموضع | العَرَض الشائع |
|---|---|
| SQL Queries | عدد كبير من الـ Queries الصغيرة، أو Query واحد بطيء |
| كود Python | Loops على عدد كبير من الـ Records، أو حسابات مكررة |
| الـ Frontend | رسم عدد كبير من الـ Elements، أو Requests متكررة من المتصفح |

والقاعدة الأولى في الأداء: **لا يُحسَّن شيء قبل قياسه**. فالحدس عن موضع البطء خاطئ في أحيان كثيرة، والتحسين في الموضع الخطأ يضيف تعقيدًا دون فائدة.

---

## Profiling

يوفر Odoo **Profiler** يسجل ما يحدث أثناء Request أو عملية: الـ Queries ومدتها، والـ Functions وزمنها.

### من الواجهة

في الـ Developer Mode، من قائمة المطور، **Enable profiling**. تُسجل بعد التفعيل كل الـ Requests في الـ Session، وتُعرض من **Settings ‣ Technical ‣ Profiling**. ويعرض كل تسجيل رسمًا يبين الزمن الذي قضته كل Function، ويُظهر الـ Queries المنفذة.

![Profiling Speedscope](../assets/screenshots/31-debugging-and-performance-1.png)

*الشكل 31.1: رسم الزمن لكل Function في Request فتح قائمة المواعيد.*

![Profiling SQL Queries](../assets/screenshots/31-debugging-and-performance-2.png)

*الشكل 31.2: SQL Queries المسجلة في الـ Request نفسه.*

### من الكود

يُستخدم الـ Profiler حول جزء محدد من الكود، في الـ Shell أو في Test:

```python
from odoo.tools.profiler import Profiler

with Profiler(db=env.cr.dbname):
    env["hospital.patient"].search([])._get_visit_counts()
```

ويُحفظ التسجيل ويُعرض من القائمة نفسها في Settings.

---

## أنماط الأداء

| النمط البطيء | البديل | الفصل |
|---|---|---|
| ‏`search` أو `search_count` داخل Loop | ‏`_read_group` أو بحث واحد بـ `in` قبل الـ Loop | 13 |
| ‏`create` أو `write` في Loop بالقيم نفسها | استدعاء واحد على Recordset أو List قيم | 13 |
| ‏`filtered` على كل Records Model لتصفيتها | ‏`search` بـ Domain | 13 |
| ‏Computed Field غير مخزن يُستخدم في البحث والتجميع بكثرة | تخزينه إن كانت قيمته لا تتغير مع الزمن | 16 |
| ‏Stored Computed Field بـ Dependencies واسعة | تضييق الـ Dependencies، أو حسابه عند الحاجة | 16 |
| ‏`browse` على IDs من مصادر مختلفة ثم الـ Loop عليها | جمعها في Recordset واحد، فيعمل الـ Prefetching | 13 |
| قراءة كل الـ Fields بـ `read()` دون تحديد | تحديد الـ Fields المطلوبة، أو `search_fetch` | 13 |

وأكثر هذه الأنماط شيوعًا وأشدها أثرًا N+1. ويكشفه `--log-sql`: إذا ظهر الـ Query نفسه يتكرر بـ IDs مختلفة مئات المرات لـ Request واحد، فهناك Loop تُنفذ Query لكل Record.

---

## Indexes

الـ **Index** في PostgreSQL يسرّع البحث في Column، مقابل تكلفة في الكتابة وفي المساحة. وقد عرض الفصل 09 الـ Attribute `index` على الـ Fields وأنواعها.

ويُضاف Index إلى الـ Fields التي:

- **تُستخدم في البحث كثيرًا:** كـ `patient_id` و`doctor_id` في المواعيد، و`national_id` في المرضى.
- **تُستخدم في الترتيب الافتراضي:** كـ `start` في المواعيد، لأن `_order` يرتب بها كل قائمة.
- **تُستخدم في الـ Access Rules:** لأن Domain الـ Permission يُضاف إلى كل Query على الـ Model.

وللبحث في أكثر من Column معًا، يُعرَّف Index مركب بـ `models.Index` الذي ذكره الفصل 17، ويُكتب Attribute في Class الـ Model:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
_doctor_start_idx = models.Index("(doctor_id, start)")
```

يخدم هذا الـ Index Constraint التعارض، الذي يبحث عن مواعيد طبيب في فترة زمنية، ويخدم لوحة المعلومات وتقرير الجدول اليومي.

ويُتحقق من أن PostgreSQL يستخدم الـ Index بالأمر `EXPLAIN ANALYZE` على الـ Query الذي يظهر في `--log-sql`:

```sql
EXPLAIN ANALYZE
SELECT id FROM hospital_appointment
WHERE doctor_id = 3 AND start >= '2026-12-01' AND start < '2026-12-02';
```

يُظهر الناتج `Index Scan` إذا استُخدم الـ Index، و`Seq Scan` إذا قُرئ الـ Table كاملًا.

---

## بيانات بحجم Production

لا تكشف Database التطوير بعشرات الـ Records مشكلات الأداء. ويوفر Odoo 20 الـ Module المسمى `populate` لتوليد بيانات تجريبية بأعداد كبيرة، وفق **Blueprint** يصف ما يُنشأ:

**`custom-addons/hospital/populate/hospital_populate.xml`**

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="fake_hospital_patients" model="populate.blueprint">
        <field name="name">Hospital - Patients</field>
        <field name="definition_xml" type="xml">
            <create model="hospital.patient" count="10000" id="patients">
                <field name="name" generator="fake.name"/>
                <field name="phone" generator="fake.phone_number"/>
            </create>
        </field>
    </record>
</odoo>
```

تُحمّل الـ Blueprints من مجلد `populate/` في الـ Modules عند تثبيت الـ Module المسمى `populate` أو تحديثه، فلا يحتاج `hospital` إلى إضافته في `depends`. وإذا ثُبِّت `populate` قبل `hospital`، فيجب تحديثه بعد تثبيت `hospital` حتى يكتشف الـ Blueprint الجديد.

ويعتمد `populate` على Library `faker` لتوليد الأسماء وأرقام الهواتف، وهي غير مثبتة مع Odoo، فتُثبَّت في الـ Virtual Environment أولًا، ثم يُثبَّت الـ Module:

```bash
.venv/bin/pip install -r odoo/addons/populate/requirements.txt
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_perf -i hospital,populate --stop-after-init
```

ثم يُنفذ الـ Blueprint بالأمر:

```bash
.venv/bin/python odoo/odoo-bin populate -c config/odoo.conf -d hospital_perf \
    -b hospital.fake_hospital_patients --scale 10
```

يضاعف `--scale` الأعداد في الـ Blueprint، فينشئ الأمر السابق مئة ألف مريض. وتُنشأ الـ Records بالـ ORM، فتمر بالـ Constraints وتعديلات `create`، فيُنشأ لكل مريض Contact كما بناه الفصل 18. ويُستخدم الـ Module على Database مخصصة لاختبار الأداء، لا على Database التطوير ولا على Production.

---

## تطبيق على المستشفى

1. **قياس قبل التحسين:** أنشئ Database باسم `hospital_perf`، وولّد مئة ألف مريض، ثم ولّد لهم مواعيد موزعة على عشرين طبيبًا من الـ Odoo Shell:

   ```python
   from datetime import timedelta
   from odoo import fields

   doctors = env["hospital.doctor"].create([{"name": f"Dr. Perf {i}"} for i in range(20)])
   patients = env["hospital.patient"].search([])
   start = fields.Datetime.now().replace(minute=0, second=0, microsecond=0)
   env["hospital.appointment"].create([
       {"patient_id": patient.id, "doctor_id": doctors[i % 20].id,
        "start": start + timedelta(minutes=30 * (i // 20))}
       for i, patient in enumerate(patients)
   ])
   env.cr.commit()
   ```

   يأخذ كل طبيب موعدًا كل نصف ساعة، وهي المدة الافتراضية للموعد، فلا تتعارض المواعيد ويقبلها Constraint التعارض.
2. **تحديد البطء:** افتح بحساب المدير قائمة المرضى، ولوحة المعلومات، وتقرير الجدول اليومي، مع `--log-sql` والـ Profiler، وسجّل لكل منها زمن الـ Response وعدد الـ Queries.
3. **التحسين:** أضف الـ Index المركب `(doctor_id, start)` إلى المواعيد، وراجع كل Computed Field يُعرض في القوائم.
4. **قياس بعد التحسين:** كرر القياس، وسجّل الفرق.

ويُضاف Logging إلى الـ Crons التي بناها الفصل 26. يُعرَّف الـ Logger مرة واحدة أعلى الملف، بعد الـ Imports الموجودة، ثم يُضاف سطر `_logger.info` في نهاية الـ Cron Method:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
import logging

from odoo import api, models

_logger = logging.getLogger(__name__)

class HospitalAppointment(models.Model):
    _name = "hospital.appointment"
    # ... existing code ...

    @api.model
    def _cron_send_reminders(self, batch_size=100):
        ...
        _logger.info("Appointment reminders: %d sent, %d remaining", len(appointments), remaining - len(appointments))
```

فيظهر في الـ Logs عمل كل تنفيذ، ويتضح عند المراجعة متى توقف الإرسال ولماذا.

---

## Summary

- يتبع التشخيص منهجية: إعادة الإنتاج، ثم الـ Logs، ثم تحديد الطبقة، ثم العزل، ثم الإصلاح مع Test يمنع العودة.
- يستخدم كل ملف Logger باسمه، وتُمرر القيم Parameters منفصلة، ولا تُسجل بيانات حساسة.
- ‏`--log-handler` يرفع مستوى Logger محدد، و`--log-sql` يكشف الـ Queries و`--dev=access` يكشف مصدر أخطاء الـ Permissions.
- لا يُحسَّن الأداء قبل قياسه بالـ Profiler من الواجهة أو من الكود.
- أكثر أنماط البطء شيوعًا N+1، ويُعالج بالتجميع والبحث الواحد قبل الـ Loops.
- تُضاف الـ Indexes إلى Fields البحث والترتيب والـ Access Rules، ويُتحقق منها بـ `EXPLAIN ANALYZE`.
- يولد الـ Module المسمى `populate` بيانات بحجم Production وفق Blueprints، عبر الـ ORM.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Logger | Object يكتب رسائل الـ Log باسم جزء محدد من الكود |
| Log Handler | إعداد يحدد مستوى Logger معين |
| Profiler | أداة تسجل زمن الـ Functions والـ Queries أثناء عملية |
| N+1 Queries | Query لكل Element في Loop بدل Query واحد للجميع |
| Index | بنية في PostgreSQL تسرع البحث في Column أو أكثر |
| Composite Index | ‏Index على أكثر من Column |
| `EXPLAIN ANALYZE` | أمر يعرض خطة تنفيذ Query وزمنه الفعلي |
| Blueprint | وصف للبيانات التي يولدها الـ Module المسمى `populate` |
| Regression Test | Test يُضاف بعد إصلاح خطأ ليمنع عودته |

---

## Review Questions

**1.** أبلغ طبيب بأن شاشة المواعيد تظهر له رسالة خطأ، ولا تظهر للمدير. ما الخطوة الأولى في التشخيص؟ ولماذا؟

> [!success]- الإجابة
> إعادة إنتاج الخطأ بحساب الطبيب نفسه، أو بحساب له الـ Groups نفسها. فاختلاف النتيجة بين الطبيب والمدير يشير إلى الـ Permissions، والمدير يملك Permissions تخفي المشكلة. ثم يُقرأ الـ Log في وقت الخطأ، ويُستخدم `--dev=access` إذا كان الخطأ رفض Permission.

**2.** ما الفرق بين السطرين التاليين؟

```python
_logger.info(f"Processed {count} appointments")
_logger.info("Processed %d appointments", count)
```

> [!success]- الإجابة
> الأول يبني النص في كل مرة حتى لو كان المستوى `INFO` غير مفعّل، ويجعل الرسالة مختلفة نصًا مع كل قيمة. والثاني لا يبني النص إلا إذا سُجلت الرسالة، ويحفظ نصها الثابت منفصلًا، فيسهل البحث عنه وتجميعه.

**3.** ظهر في `--log-sql` عند فتح قائمة المرضى الـ Query نفسه يتكرر مئة مرة، بـ ID مريض مختلف في كل مرة، على Table المواعيد. ما السبب المحتمل وأين تبحث؟

> [!success]- الإجابة
> ‏Computed Field معروض في القائمة يُحسب ببحث لكل مريض، أي N+1. يُبحث في Compute Methods المرضى عن `search` أو `search_count` داخل الـ Loop، كما في `appointment_count`، ويُعاد كتابته بـ `_read_group` واحد لكل الـ Records.

**4.** لماذا يُضاف Index على الـ Fields المستخدمة في الـ Access Rules تحديدًا؟

> [!success]- الإجابة
> لأن Domain الـ Permission يُضاف إلى كل Query على الـ Model للمستخدمين المقيدين به، فأي بطء في تقييمه يبطئ كل شاشة وكل بحث لهؤلاء المستخدمين.

**5.** ولّد مطور بيانات بـ `populate` على Database التطوير، ثم احتاج إلى Test يدوي لسيناريو محدد. ما المشكلة في هذا الاختيار؟

> [!success]- الإجابة
> تصبح Database التطوير مثقلة بمئات الآلاف من الـ Records، فتبطؤ في الاستخدام اليومي، ويصعب العثور على بيانات السيناريوهات اليدوية بينها. يُستخدم `populate` على Database مخصصة لاختبار الأداء.

**6.** أضاف مطور Index على كل Fields الموعد لتحسين الأداء. ما الأثر السلبي؟

> [!success]- الإجابة
> كل Index يحتاج إلى تحديث عند كل إنشاء أو تعديل، فتبطؤ الكتابة، ويزيد حجم الـ Database. ولا تفيد الـ Indexes على Fields لا يُبحث فيها ولا يُرتب بها. تُضاف الـ Indexes بناءً على القياس والاستخدام الفعلي.

---

## Sources

- [Odoo 20 — Performance](https://www.odoo.com/documentation/20.0/developer/reference/backend/performance.html)
- [Odoo 20 — Command-line Interface: Logging](https://www.odoo.com/documentation/20.0/developer/reference/cli.html)
- [Odoo 20 — Populate](https://www.odoo.com/documentation/20.0/developer/reference/backend/populate.html)
- [Odoo 20 — `addons/populate/README.md`](https://github.com/odoo/odoo/blob/20.0/addons/populate/README.md)
- [PostgreSQL — Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- [Python — logging](https://docs.python.org/3/library/logging.html)

---

**Previous:** [30 Testing](30%20Testing.md) · [Syllabus](../SYLLABUS.md) · **Next:** [32 Deployment and Backup](32%20Deployment%20and%20Backup.md)
