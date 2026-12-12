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
- [[#تشخيص أخطاء الصلاحيات|تشخيص أخطاء الصلاحيات]]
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

عرض الفصل 06 أدوات التشخيص في بيئة التطوير: الـ Debugger، والـ Developer Mode، والـ Odoo Shell. لكن كثيرًا من المشكلات لا تظهر في بيئة التطوير: خطأ لا يحدث إلا مع بيانات مستخدم معين، أو شاشة تفتح في ثانية مع مئة موعد، وفي عشرين ثانية مع مئة ألف.

يعرض هذا الفصل التشخيص حين لا يتاح الـ Debugger، اعتمادًا على الـ Logs، ثم ينتقل إلى الأداء: كيف يُقاس، وأين تكمن الأسباب الشائعة لبطئه في Odoo، وكيف تُعالج. ويختم بأداة يوفرها Odoo 20 لتوليد بيانات بحجم Production لاختبار الأداء قبل النشر.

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

1. **إعادة إنتاج الخطأ:** بالمستخدم نفسه، أو بمستخدم بالـ Groups نفسها، وبالبيانات نفسها. فكثير من الأخطاء ترتبط بصلاحيات المستخدم أو بحالة سجل معين.
2. **قراءة الـ Logs:** في وقت الخطأ، بدءًا من أسطر `ERROR` و`WARNING`، وقراءة الـ Traceback من الأسفل كما شرح الفصل 05.
3. **تحديد الطبقة:** هل الخطأ في الواجهة، فيظهر في Console المتصفح، أم في الـ Server، فيظهر في الـ Logs؟ وهل هو في الكود المخصص أم في Module قياسي؟
4. **عزل السبب:** باختبار يعيد إنتاج الخطأ، كما عرض الفصل 30، أو بالـ Odoo Shell.
5. **الإصلاح والتحقق:** ويبقى الاختبار الذي أعاد إنتاج الخطأ جزءًا من الاختبارات، فيمنع عودته.

---

## ‏Logging في الكود

يستخدم كل ملف Python في Odoo الـ Module القياسي `logging`، بـ Logger يحمل اسم الملف:

```python
import logging

_logger = logging.getLogger(__name__)
```

ويصبح اسم الـ Logger مسار الملف، مثل `odoo.addons.hospital.models.hospital_appointment`، وهو ما يظهر في كل سطر Log كما وصفه الفصل 05.

| المستوى | الاستخدام في الكود |
|---|---|
| `_logger.debug` | تفاصيل لا تُعرض إلا عند التشخيص |
| `_logger.info` | أحداث عادية مهمة، كانتهاء Cron بعدد ما عالجه |
| `_logger.warning` | وضع غير متوقع لم يوقف العمل، كمريض دون بريد في تذكير |
| `_logger.error` | فشل عملية، ويُستخدم عادة مع الاستثناءات التي تُعالج ولا تُرفع |
| `_logger.exception` | مثل `error`، ويضيف الـ Traceback تلقائيًا |

```python
_logger.info("Sent %d appointment reminders, %d remaining", len(appointments), remaining)
```

وتُمرر القيم معاملات منفصلة بالصيغة `%s` و`%d`، لا بـ f-string. فبهذا لا يُبنى النص إلا إذا كان المستوى مفعّلًا، ويُخزّن النص الثابت للرسالة منفصلًا عن قيمها، فيسهل البحث عنه وتجميعه في أدوات مراقبة الـ Logs.

> [!WARNING]
> لا تُكتب في الـ Logs بيانات حساسة: كلمات المرور، ومفاتيح الـ API، والبيانات الطبية للمرضى. فالـ Logs تُخزن في ملفات، ويصل إليها من يدير الـ Server، وتُنقل أحيانًا إلى أنظمة مراقبة خارجية.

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
| `--log-sql` | اختصار لـ `--log-handler=odoo.sql_db:DEBUG`: تسجيل كل استعلامات SQL |
| `--log-web` | اختصار لـ `--log-handler=odoo.http:DEBUG`: تسجيل طلبات HTTP |
| `--logfile=PATH` | كتابة الـ Logs في ملف بدل الـ Terminal |

ويفيد `--log-sql` في رؤية الاستعلامات التي يولدها الـ ORM لعملية معينة، وهو من أسرع الطرق لاكتشاف مشكلة N+1.

---

## تشخيص أخطاء الصلاحيات

عندما يرى المستخدم رسالة رفض صلاحية، تبين الرسالة الـ Groups التي تملك الصلاحية، كما عرض الفصل 10. لكن معرفة الموضع الذي طُلبت فيه القراءة الممنوعة قد يحتاج أكثر من ذلك، لأن الرفض قد يحدث في Computed Field أو علاقة لم يقصد الكود قراءتها.

ويفيد هنا الخيار `--dev=access` الذي عرضه الفصل 05: يسجل الـ Traceback الكامل لكل `AccessError` في الـ Logs، فيظهر السطر في الكود الذي طلب الوصول.

---

## الأداء في Odoo

يقضي طلب نموذجي في Odoo وقته في ثلاثة مواضع:

| الموضع | العَرَض الشائع |
|---|---|
| استعلامات SQL | عدد كبير من الاستعلامات الصغيرة، أو استعلام واحد بطيء |
| كود Python | حلقات على عدد كبير من السجلات، أو حسابات مكررة |
| الواجهة الأمامية | رسم عدد كبير من العناصر، أو طلبات متكررة من المتصفح |

والقاعدة الأولى في الأداء: **لا يُحسَّن شيء قبل قياسه**. فالحدس عن موضع البطء خاطئ في أحيان كثيرة، والتحسين في الموضع الخطأ يضيف تعقيدًا دون فائدة.

---

## Profiling

يوفر Odoo **Profiler** يسجل ما يحدث أثناء طلب أو عملية: الاستعلامات ومدتها، والدوال وزمنها.

### من الواجهة

في الـ Developer Mode، من قائمة المطور، **Enable profiling**. تُسجل بعد التفعيل كل الطلبات في الجلسة، وتُعرض من **Settings ‣ Technical ‣ Profiling**. ويعرض كل تسجيل رسمًا يبين الزمن الذي قضته كل دالة، ويُظهر الاستعلامات المنفذة.

![Profiling Speedscope](../assets/screenshots/31-debugging-and-performance-1.png)

*الشكل 31.1: رسم الزمن لكل دالة في طلب فتح قائمة المواعيد.*

![Profiling SQL Queries](../assets/screenshots/31-debugging-and-performance-2.png)

*الشكل 31.2: استعلامات SQL المسجلة في الطلب نفسه.*

### من الكود

يُستخدم الـ Profiler حول جزء محدد من الكود، في الـ Shell أو في اختبار:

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
| ‏`search` أو `search_count` داخل حلقة | ‏`_read_group` أو بحث واحد بـ `in` قبل الحلقة | 13 |
| ‏`create` أو `write` في حلقة بالقيم نفسها | استدعاء واحد على Recordset أو قائمة قيم | 13 |
| ‏`filtered` على كل سجلات Model لتصفيتها | ‏`search` بـ Domain | 13 |
| ‏Computed Field غير مخزن يُستخدم في البحث والتجميع بكثرة | تخزينه إن كانت قيمته لا تتغير مع الزمن | 16 |
| ‏Computed Field مخزن بـ Dependencies واسعة | تضييق الـ Dependencies، أو حسابه عند الحاجة | 16 |
| ‏`browse` على معرفات من مصادر مختلفة ثم الحلقة عليها | جمعها في Recordset واحد، فيعمل الـ Prefetching | 13 |
| قراءة كل الـ Fields بـ `read()` دون تحديد | تحديد الـ Fields المطلوبة، أو `search_fetch` | 13 |

وأكثر هذه الأنماط شيوعًا وأشدها أثرًا N+1. ويكشفه `--log-sql`: إذا ظهر الاستعلام نفسه يتكرر بمعرفات مختلفة مئات المرات لطلب واحد، فهناك حلقة تُنفذ استعلامًا لكل سجل.

---

## Indexes

الـ **Index** في PostgreSQL يسرّع البحث في عمود، مقابل تكلفة في الكتابة وفي المساحة. وقد عرض الفصل 09 الخاصية `index` على الـ Fields وأنواعها.

ويُضاف Index إلى الـ Fields التي:

- **تُستخدم في البحث كثيرًا:** كـ `patient_id` و`doctor_id` في المواعيد، و`national_id` في المرضى.
- **تُستخدم في الترتيب الافتراضي:** كـ `start` في المواعيد، لأن `_order` يرتب بها كل قائمة.
- **تُستخدم في قواعد الصلاحيات:** لأن Domain الصلاحية يُضاف إلى كل استعلام على الـ Model.

وللبحث في أكثر من عمود معًا، يُعرَّف Index مركب بـ `models.Index` الذي ذكره الفصل 17، ويُكتب Attribute في Class الـ Model:

**`custom-addons/hospital/models/hospital_appointment.py`**

```python
_doctor_start_idx = models.Index("(doctor_id, start)")
```

يخدم هذا الـ Index قيد التعارض، الذي يبحث عن مواعيد طبيب في فترة زمنية، ويخدم لوحة المعلومات وتقرير الجدول اليومي.

ويُتحقق من أن PostgreSQL يستخدم الـ Index بالأمر `EXPLAIN ANALYZE` على الاستعلام الذي يظهر في `--log-sql`:

```sql
EXPLAIN ANALYZE
SELECT id FROM hospital_appointment
WHERE doctor_id = 3 AND start >= '2026-12-01' AND start < '2026-12-02';
```

يُظهر الناتج `Index Scan` إذا استُخدم الـ Index، و`Seq Scan` إذا قُرئ الجدول كاملًا.

---

## بيانات بحجم Production

لا تكشف Database التطوير بعشرات السجلات مشكلات الأداء. ويوفر Odoo 20 الـ Module المسمى `populate` لتوليد بيانات تجريبية بأعداد كبيرة، وفق **Blueprint** يصف ما يُنشأ:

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

ويعتمد `populate` على مكتبة `faker` لتوليد الأسماء وأرقام الهواتف، وهي غير مثبتة مع Odoo، فتُثبَّت في الـ Virtual Environment أولًا، ثم يُثبَّت الـ Module:

```bash
.venv/bin/pip install -r odoo/addons/populate/requirements.txt
.venv/bin/python odoo/odoo-bin -c config/odoo.conf -d hospital_perf -i hospital,populate --stop-after-init
```

ثم يُنفذ الـ Blueprint بالأمر:

```bash
.venv/bin/python odoo/odoo-bin populate -c config/odoo.conf -d hospital_perf \
    -b hospital.fake_hospital_patients --scale 10
```

يضاعف `--scale` الأعداد في الـ Blueprint، فينشئ الأمر السابق مئة ألف مريض. وتُنشأ السجلات بالـ ORM، فتمر بالقيود وتعديلات `create`، فيُنشأ لكل مريض Contact كما بناه الفصل 18. ويُستخدم الـ Module على Database مخصصة لاختبار الأداء، لا على Database التطوير ولا على Production.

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

   يأخذ كل طبيب موعدًا كل نصف ساعة، وهي المدة الافتراضية للموعد، فلا تتعارض المواعيد ويقبلها قيد التعارض.
2. **تحديد البطء:** افتح بحساب المدير قائمة المرضى، ولوحة المعلومات، وتقرير الجدول اليومي، مع `--log-sql` والـ Profiler، وسجّل لكل منها زمن الاستجابة وعدد الاستعلامات.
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

- يتبع التشخيص منهجية: إعادة الإنتاج، ثم الـ Logs، ثم تحديد الطبقة، ثم العزل، ثم الإصلاح مع اختبار يمنع العودة.
- يستخدم كل ملف Logger باسمه، وتُمرر القيم معاملات منفصلة، ولا تُسجل بيانات حساسة.
- ‏`--log-handler` يرفع مستوى Logger محدد، و`--log-sql` يكشف الاستعلامات و`--dev=access` يكشف مصدر أخطاء الصلاحيات.
- لا يُحسَّن الأداء قبل قياسه بالـ Profiler من الواجهة أو من الكود.
- أكثر أنماط البطء شيوعًا N+1، ويُعالج بالتجميع والبحث الواحد قبل الحلقات.
- تُضاف الـ Indexes إلى Fields البحث والترتيب وقواعد الصلاحيات، ويُتحقق منها بـ `EXPLAIN ANALYZE`.
- يولد الـ Module المسمى `populate` بيانات بحجم Production وفق Blueprints، عبر الـ ORM.

---

## Key Terms

| المصطلح | التعريف |
|---|---|
| Logger | كائن يكتب رسائل الـ Log باسم جزء محدد من الكود |
| Log Handler | إعداد يحدد مستوى Logger معين |
| Profiler | أداة تسجل زمن الدوال والاستعلامات أثناء عملية |
| N+1 Queries | استعلام لكل عنصر في حلقة بدل استعلام واحد للجميع |
| Index | بنية في PostgreSQL تسرع البحث في عمود أو أكثر |
| Composite Index | ‏Index على أكثر من عمود |
| `EXPLAIN ANALYZE` | أمر يعرض خطة تنفيذ استعلام وزمنه الفعلي |
| Blueprint | وصف للبيانات التي يولدها الـ Module المسمى `populate` |
| Regression Test | اختبار يُضاف بعد إصلاح خطأ ليمنع عودته |

---

## Review Questions

**1.** أبلغ طبيب بأن شاشة المواعيد تظهر له رسالة خطأ، ولا تظهر للمدير. ما الخطوة الأولى في التشخيص؟ ولماذا؟

> [!success]- الإجابة
> إعادة إنتاج الخطأ بحساب الطبيب نفسه، أو بحساب له الـ Groups نفسها. فاختلاف النتيجة بين الطبيب والمدير يشير إلى الصلاحيات، والمدير يملك صلاحيات تخفي المشكلة. ثم يُقرأ الـ Log في وقت الخطأ، ويُستخدم `--dev=access` إذا كان الخطأ رفض صلاحية.

**2.** ما الفرق بين السطرين التاليين؟

```python
_logger.info(f"Processed {count} appointments")
_logger.info("Processed %d appointments", count)
```

> [!success]- الإجابة
> الأول يبني النص في كل مرة حتى لو كان المستوى `INFO` غير مفعّل، ويجعل الرسالة مختلفة نصًا مع كل قيمة. والثاني لا يبني النص إلا إذا سُجلت الرسالة، ويحفظ نصها الثابت منفصلًا، فيسهل البحث عنه وتجميعه.

**3.** ظهر في `--log-sql` عند فتح قائمة المرضى الاستعلام نفسه يتكرر مئة مرة، بمعرف مريض مختلف في كل مرة، على جدول المواعيد. ما السبب المحتمل وأين تبحث؟

> [!success]- الإجابة
> ‏Computed Field معروض في القائمة يُحسب ببحث لكل مريض، أي N+1. يُبحث في Compute Methods المرضى عن `search` أو `search_count` داخل الحلقة، كما في `appointment_count`، ويُعاد كتابته بـ `_read_group` واحد لكل السجلات.

**4.** لماذا يُضاف Index على الـ Fields المستخدمة في قواعد الصلاحيات تحديدًا؟

> [!success]- الإجابة
> لأن Domain الصلاحية يُضاف إلى كل استعلام على الـ Model للمستخدمين المقيدين به، فأي بطء في تقييمه يبطئ كل شاشة وكل بحث لهؤلاء المستخدمين.

**5.** ولّد مطور بيانات بـ `populate` على Database التطوير، ثم احتاج إلى اختبار يدوي لسيناريو محدد. ما المشكلة في هذا الاختيار؟

> [!success]- الإجابة
> تصبح Database التطوير مثقلة بمئات الآلاف من السجلات، فتبطؤ في الاستخدام اليومي، ويصعب العثور على بيانات السيناريوهات اليدوية بينها. يُستخدم `populate` على Database مخصصة لاختبار الأداء.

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
